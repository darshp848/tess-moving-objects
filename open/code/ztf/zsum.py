"""Sum of ZTF difference images along every orbit of the cloud. python zsum.py C16 [DAYS]
1. Every cutout is weighted by its local noise, convolved with its own PSF (numerator A, denominator B), put on a 1 arcsec grid around the middle of the cloud.
2. Every track is written as place at mid-sector plus five numbers times fixed shapes.
3. The search starts with the images near mid-sector (all tracks of the cloud about 1.8 arcsec apart); for the cloud and for equal clouds shifted on a 22 arcsec grid the best 200 trials grow outward to all images, with new tracks of the cloud around each at every step.
4. Planted stars: own PSF, at random orbits of the cloud, each in one of the shifted regions, brightness from TESS and 0.7 mag fainter, put in the raw cutouts. Found: refined S/N above the limit (p < 0.01: above every clean region when there are fewer than 199) within 3 arcsec of the planted path."""
import sys, os, json, time, math, warnings, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, shift, uniform_filter; from scipy.signal import fftconvolve; from scipy.spatial import cKDTree
from numba import njit, get_num_threads
warnings.filterwarnings('ignore'); S = os.environ['S'] + '/ztf/'; COL = dict(zg=.7, zr=0., zi=-.2); GRID = 22; CAP = .15; DENSE = 120000; TOL = 4.; STARS = not os.environ.get('NOSTARS')
def exp_sn(m, b): return float(10**(-.4 * (m - 25)) * np.sqrt(np.median(b[b > 0])))
def maps(f, r, plants=None, rmag=21.5):
    """A, B on the 1 arcsec grid. plants: list of (E, N, r magnitude)."""
    z = np.load(f); d = z['d'].astype(float); psf = z['psf'].astype(float); psf = np.where(np.isfinite(psf), psf, 0); psf /= psf.sum(); cx, cy = z['cx'], z['cy']; zp = float(z['zp']); half = int(z['half']); P = psf.shape[0] // 2
    fin = np.isfinite(d) & (d > -1e4)
    if fin.mean() < .3: return 'blank'
    med = np.median(d[fin]); sd = 1.4826 * np.median(np.abs(d[fin] - med))
    if not .5 < sd < 500: return 'noise %.2f' % sd
    if (np.abs(d[fin] - med) < .02 * sd).mean() > .2: return 'nearly blank'
    if plants is not None:
        for E, N, m in plants:
            x, y = cx @ [1, E, N], cy @ [1, E, N]; ix, iy = int(round(x)), int(round(y))
            if P < ix < d.shape[1] - P - 1 and P < iy < d.shape[0] - P - 1: d[iy - P:iy + P + 1, ix - P:ix + P + 1] += 10**(-.4 * (m + COL[r['f']] - zp)) * shift(psf, (y - iy, x - ix), order=3)
    star = np.unpackbits(z['star'])[:d.size].reshape(d.shape).astype(bool) if z['star'].size and STARS else np.zeros(d.shape, bool)          # pixels of catalogued stars (ZTF mask bit 1) are left out
    bad = ~fin | star | (np.abs(d - med) > 40 * sd); c = np.where(bad, 0, np.clip(d - med, -5 * sd, 5 * sd))**2; loc = np.sqrt(np.maximum(uniform_filter(c, 21), 0) / np.maximum(uniform_filter((~bad).astype(float), 21), .1)); s = np.maximum(sd, loc); w = np.where(bad, 0, 1 / s**2); d = np.where(bad, 0, d - med)
    k = psf[::-1, ::-1]; g = 10**(.4 * (zp - 25 - COL[r['f']])); a = g * fftconvolve(d * w, k, 'same'); b = g * g * np.clip(fftconvolve(w, k * k, 'same'), 0, None); mb = np.median(b[~bad]); e = b < .4 * mb; a[e] = 0; b[e] = 0
    m5 = 25 - 2.5 * math.log10(5 / math.sqrt(mb))
    if not 18.5 < m5 < 22.3: return 'depth %.1f' % m5
    n = np.arange(-half, half + 1.); E, N = np.meshgrid(n, n); X = cx[0] + cx[1] * E + cx[2] * N; Y = cy[0] + cy[1] * E + cy[2] * N
    a, b = [map_coordinates(q, [Y, X], order=1, cval=0).astype('f4') for q in (a, b)]; g = b > 0; v = a[g] / np.sqrt(b[g])
    if g.mean() < .3: return 'mostly masked'
    n = max(1.4826 * np.median(np.abs(v)), .8)
    if n > 1.8: return 'residuals %.1f' % n
    v = np.where(g, a / np.sqrt(np.where(g, b, 1)), 0); q = np.sqrt(np.maximum(uniform_filter(np.clip(v, -4 * n, 4 * n)**2, 61), 0) / np.maximum(uniform_filter(g.astype(float), 61), .05)); q = np.maximum(q, n).astype('f4')          # where star residuals raise the scatter, the weight goes down
    a /= q * q; b /= q * q; v = np.abs(a) / np.sqrt(np.where(g, b, 1)); bad = v > max(8, 2 * exp_sn(rmag, b) + 4); a[bad] = 0; b[bad] = 0
    lim = max(3.5, exp_sn(rmag, b) + 2); m = v > lim; a[m] = np.sign(a[m]) * lim * np.sqrt(b[m]); return a, b, m5          # one image never votes with more than the expected S/N + 2
@njit(fastmath=True, cache=True)
def coarse(A, B, off, sx, sy, n, bs, bt):
    """A, B: blocks laid in one array, off = index of the centre and row length per block; sx, sy: shape shift. bs, bt: best S/N^2-signed and trial per place on an n x n area."""
    T, F = sx.shape; h = n // 2; a = np.zeros(n, np.float32); b = np.zeros(n, np.float32)
    for y in range(n):
        for t in range(T):
            a[:] = 0; b[:] = 0
            for f in range(F):
                H = off[f, 1]; i = off[f, 0] + (H + sy[t, f] + y - h) * (2 * H + 1) + H + sx[t, f] - h
                for x in range(n): a[x] += A[i + x]; b[x] += B[i + x]
            for x in range(n):
                if a[x] > 0 and a[x] * a[x] > bs[y, x] * b[x]: bs[y, x] = a[x] * a[x] / b[x]; bt[y, x] = t
@njit(fastmath=True, cache=True)
def fine(A, B, off, X, Y):
    """Bilinear sums per image. X, Y: (trials, images) arcsec from the middle."""
    T, F = X.shape; o = np.zeros((T, 2))
    for t in range(T):
        for f in range(F):
            H = off[f, 1]; x = X[t, f] + H; y = Y[t, f] + H; i = int(x); j = int(y)
            if i < 0 or j < 0 or i >= 2 * H or j >= 2 * H: continue
            u = x - i; v = y - j; W = 2 * H + 1; k = off[f, 0] + j * W + i
            o[t, 0] += (A[k] * (1 - u) + A[k + 1] * u) * (1 - v) + (A[k + W] * (1 - u) + A[k + W + 1] * u) * v; o[t, 1] += (B[k] * (1 - u) + B[k + 1] * u) * (1 - v) + (B[k + W] * (1 - u) + B[k + W + 1] * u) * v
    return o
def lay(M): off = np.zeros((len(M), 2), np.int64); off[:, 1] = [m.shape[0] // 2 for m in M]; off[1:, 0] = np.cumsum([m.size for m in M])[:-1]; return np.concatenate([m.ravel() for m in M]), off
class Run:
    def __init__(s, no, days=32, make=None, pool=5, shapes=None, log=print):
        import cloud; s.no = no; s.log = log; L = json.load(open(f'{S}cut/{no}/list.json')); s.f = {}; s.t0 = time.time()
        mk = make or (lambda seed, n: cloud.Cloud(no, n=n, seed=seed)); C = mk(0, 3000); s.C = C; L = [r for r in L if abs(r['t'] - C.mjd0) <= days and os.path.exists(f"{S}cut/{no}/{r['name']}.npz")]; s.skip = {}
        s.cs = [C] + [mk(i, 4000) for i in range(1, pool)]; s.other = mk(77, 3000); s.L = L; s.V = C.o['V']; s.load(None)
        T = np.array([r['t'] for r in s.L]); s.mid = np.array([[float(np.load(s.p(r))[k]) for k in ('ra', 'de')] for r in s.L])
        def rel(c, t, m): ra, de = c.places(t, 'ztf'); return ((ra - m[0] + 180) % 360 - 180) * np.cos(np.radians(m[1])) * 3600, (de - m[1]) * 3600
        s.X = np.concatenate([np.array([rel(c, t, m) for t, m in zip(T, s.mid)]).transpose(2, 1, 0) for c in s.cs]).astype('f4')          # orbit, axis, image
        ra, de = C.places(C.mjd0, None); m = np.median(ra), np.median(de); s.P0 = np.concatenate([np.array(rel_geo(c, C.mjd0, m)).T for c in s.cs]).astype('f4')
        s.Xo = np.array([rel(s.other, t, m) for t, m in zip(T, s.mid)]).transpose(2, 1, 0)
        s.keep = np.abs(s.X).max((1, 2)) < 640; q = np.array([a.shape[0] // 2 for a in s.A]); s.sh = s.X - s.P0[:, :, None]; s.R0 = float(np.percentile(np.hypot(*s.P0.T), 98)); s.pad = np.abs(s.sh).max((0, 1)); s.half = q
        s.nreal = len(s.sh); w = np.sqrt(np.tile(s.W / s.W.sum(), 2)); Z = s.sh.reshape(len(s.sh), -1) * w; u = np.unique(Z.round(3), axis=0, return_index=True)[1]; u = u[s.keep[u]]; tr = cKDTree(Z[u]); g = np.random.default_rng(4); a = g.choice(np.flatnonzero(s.keep), DENSE); nb = tr.query(Z[a], k=13)[1]          # the cloud is filled up between neighbouring orbits
        c = g.normal(0, .45, (DENSE, 4)).astype('f4'); D = s.sh[a].copy()
        for m in range(4): k = u[nb[np.arange(DENSE), g.integers(1, 13, DENSE)]]; D += c[:, m, None, None] * (s.sh[k] - s.sh[a])
        s.src = np.r_[np.arange(len(s.sh)), a]; s.sh = np.concatenate([s.sh, D]); M = s.sh.reshape(len(s.sh), -1) * w; s.zc = M.mean(0); s.V4 = np.linalg.svd(M[::15] - s.zc, full_matrices=False)[2][:6]; s.pc = (M - s.zc) @ s.V4.T
        # blocks of images close in time, in which no orbit moves relative to the middle by more than 0.8 arcsec
        s.blk = []; i = 0
        while i < len(T):
            j = i + 1
            while j < len(T) and np.percentile(np.abs(s.sh[:, :, j] - s.sh[:, :, i]), 98) < .8 and q[j] == q[i] or (j < len(T) and T[j] - T[i] < .02 and q[j] == q[i]): j += 1
            s.blk.append((i, j)); i = j
    def p(s, r): return f"{S}cut/{s.no}/{r['name']}.npz"
    def load(s, plants):
        A, B, K = [], [], []
        for i, r in enumerate(s.L):
            q = maps(s.p(r), r, None if plants is None else plants[i], s.V - .2)
            if isinstance(q, str): s.skip[q.split()[0]] = s.skip.get(q.split()[0], 0) + 1; continue
            A.append(q[0]); B.append(q[1]); K.append(r)
        if plants is not None: assert len(K) == len(s.L); 
        s.L = K; W = np.array([b[b.shape[0] // 2 - 100:b.shape[0] // 2 + 101:7, ::7].mean() for b in B])
        if plants is None:
            s.fr = np.ones(len(W))
            for _ in range(20): w = W * s.fr; s.fr = np.minimum(1, s.fr * np.minimum(1, CAP * w.sum() / w)) if len(W) > 7 else s.fr
            s.W = W * s.fr
        s.A = [a * f for a, f in zip(A, s.fr)]; s.B = [b * f for b, f in zip(B, s.fr)]; s.lim = None
    def prep(s):
        """Linear form of the cloud: track = place at mid-sector + 5 numbers times fixed shapes (exact to 0.1 arcsec), and the windows of the growing search."""
        s.pc = s.pc[:, :5]; F = len(s.L); M = s.sh.reshape(len(s.sh), -1); s.shm = M.mean(0); p0 = s.pc.mean(0); s.pc = s.pc - p0; g = np.random.default_rng(3).choice(len(M), 20000); Gc = np.linalg.lstsq(s.pc[g], M[g] - s.shm, rcond=None)[0]; s.G = np.zeros((7, 2 * F)); s.G[0, :F] = 1; s.G[1, F:] = 1; s.G[2:] = Gc; s.linerr = float(np.percentile(np.abs(s.pc[g] @ Gc + s.shm - M[g]), 99))
        ok = np.flatnonzero(s.keep); s.tree = cKDTree(np.concatenate([s.pc[ok], s.pc[s.nreal:]])); s.sd = np.r_[0, 0, s.pc.std(0)]; dt = np.abs(np.array([r['t'] for r in s.L]) - s.C.mjd0); s.win = []
        for w in (32.1, 26, 21, 17, 14, 11, 9, 7, 5): 
            g = dt <= w if w < 32 else dt < 99
            if g.sum() < 3 or (s.win and s.W[g].sum() < .12 * s.W.sum()): break
            if s.win and g.sum() == s.win[-1].sum(): continue
            s.win.append(g); n, u = s.shapes(g)
            if n <= s.nsh: break
        s.win = s.win[::-1]; s.first = u; s.cells = n
    def metric(s, g): W = np.where(g, s.W, 0); W = np.tile(W / W.sum(), 2); return (s.G * W) @ s.G.T
    def shapes(s, g, cell=1.8):
        """Tracks that cover the cloud in this window, about CELL arcsec (rms) apart."""
        W = np.sqrt(np.where(g, s.W, 0)); W = np.tile(W / np.sqrt((W**2).sum()), 2); D = (s.pc @ s.G[2:]) * W; k = slice(None, None, 9); V = np.linalg.svd(D[k] - D[k].mean(0), full_matrices=False)[2][:5]; q = np.rint(D @ V.T / cell).astype(np.int32); u = np.unique(q, axis=0, return_index=True)[1]; return len(u), u
    def ev(s, A, B, off, g, th): X = th @ s.G[:, np.r_[g, g]] + s.shm[np.r_[g, g]]; n = int(g.sum()); o = fine(A, B, off[g], X[:, :n].copy(), X[:, n:].copy()); return o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9))
    def search(s, nsh=7000, inner=162, K=int(os.environ.get('KEEP', 200)), M=int(os.environ.get('KIDS', 60))):
        """Growing search. First the images near mid-sector on a full set of tracks; the KEEP best trials of every region then grow with the window, with fresh tracks of the cloud around each."""
        s.nsh = nsh; h = inner; n = 2 * h + 1
        if not hasattr(s, 'win'): s.prep()
        g = s.win[0]; F = len(s.L); ix = s.first; A_, B_, sx, sy = [], [], [], []; X = s.pc[ix] @ s.G[2:] + s.shm; fit = np.ones(len(ix), bool)
        for i, j in s.blk:
            m = [f for f in range(i, j) if g[f]]
            if m: A_.append(np.sum([s.A[f] for f in m], 0)); B_.append(np.sum([s.B[f] for f in m], 0)); sx.append(X[:, m].mean(1)); sy.append(X[:, [f + F for f in m]].mean(1)); fit &= (np.abs(sx[-1]) + h + 1 < A_[-1].shape[0] // 2) & (np.abs(sy[-1]) + h + 1 < A_[-1].shape[0] // 2)
        A, off = lay(A_); B, _ = lay(B_); ix = ix[fit]; s.lost = 1 - fit.mean(); s.nshape = len(ix); bs = np.zeros((n, n), np.float32); bt = np.zeros((n, n), np.int32); coarse(A, B, off, np.rint(np.array(sx).T[fit]).astype(np.int64), np.rint(np.array(sy).T[fit]).astype(np.int64), n, bs, bt)
        A, off = lay(s.A); B, _ = lay(s.B); R = max(s.R0, 6.); m = int((h - R) // GRID); yy, xx = np.mgrid[-h:h + 1, -h:h + 1]; out = {}; rg = np.random.default_rng(2); Pi = np.diag(1 / np.r_[(R / 2)**2, (R / 2)**2, np.maximum(s.sd[2:], .05)**2]); LL = [np.linalg.cholesky(np.linalg.inv(Pi + s.metric(w))) for w in s.win]          # moves that shift the window by about 1 arcsec and are free outside it
        for j in range(-m, m + 1):
            for i in range(-m, m + 1):
                d = (xx - i * GRID)**2 + (yy - j * GRID)**2 <= R * R; y, x = np.nonzero(d); o = np.argsort(-bs[y, x])[:K]; th = np.c_[x[o] - h, y[o] - h, s.pc[ix[bt[y[o], x[o]]]]].astype(float); c = np.array([i, j]) * GRID
                for a, w in enumerate(s.win):
                    rounds = ([(LL[a - 1], 1.)] if a else []) + [(LL[a], 1.), (LL[a], .45)] + ([(LL[a], .45), (LL[a], .2)] if a == len(s.win) - 1 else [])
                    for L, f in rounds:
                        new = np.concatenate([th, (th[:, None] + f * (rg.normal(size=(len(th), M, 7)) @ L.T)).reshape(-1, 7)]); new = new[np.hypot(new[:, 0] - c[0], new[:, 1] - c[1]) <= R + 1]; v = s.ev(A, B, off, w, new); o = np.argsort(-v)[:3 * K]; par = o; ok = s.tree.query(new[o][:, 2:], distance_upper_bound=TOL)[0] < TOL; o = o[ok]
                        if not len(o): break
                        q = np.unique(np.rint(new[o] @ np.linalg.cholesky(s.metric(w) + 1e-6 * np.eye(7)) / .8).astype(np.int32), axis=0, return_index=True)[1]; o = o[np.sort(q)][:K if a < len(s.win) - 1 else max(20, K // 4)]; th = new[o]; vb = v[o]
                    if not len(o): break
                out[i, j] = (float(vb[0]), th[0]) if len(o) else (0., np.r_[c, np.zeros(5)])
        return out
    def track(s, b): X = b[1] @ s.G + s.shm; return X[:len(s.L)], X[len(s.L):]
    def single(s, b): X, Y = s.track(b); return np.array([fine(s.A[i].ravel(), s.B[i].ravel(), np.array([[0, s.half[i]]]), np.array([[X[i]]], float), np.array([[Y[i]]], float))[0] for i in range(len(X))])
def rel_geo(c, t, m): ra, de = c.places(t, None); return ((ra - m[0] + 180) % 360 - 180) * np.cos(np.radians(m[1])) * 3600, (de - m[1]) * 3600
def main(no, days=32, make=None, truth=None, plant=True, nsh=int(os.environ.get('NSH', 7000))):
    s = Run(no, days, make); print(no, 'loaded %.0fs' % (time.time() - s.t0), 'images', len(s.L), 'blocks', len(s.blk), flush=True)
    if len(s.L) < 3: return dict(no=no, days=days, n=len(s.L), note='fewer than 3 usable images', skipped=s.skip)
    r = s.V - .2; W = s.W.sum(); cov = float(np.mean([(b > 0).mean() for b in s.B])); out = dict(no=no, days=days, n=len(s.L), nights=len({int(x['t']) for x in s.L}), bands={k: sum(x['f'] == k for x in s.L) for k in COL}, skipped=s.skip, blocks=len(s.blk), R=round(s.R0, 1), V=round(s.V, 2), expected_sn=round(10**(-.4 * (r - 25)) * math.sqrt(W), 1), expected_sn_07=round(10**(-.4 * (r + .7 - 25)) * math.sqrt(W), 1), good_pixels=round(cov, 2), heaviest=round(float(s.W.max() / W), 3))
    F = s.search(nsh); on = F.pop((0, 0)); c = np.sort([v[0] for v in F.values()])[::-1]; thr = c[max(0, math.ceil(.01 * (len(c) + 1)) - 2)] if len(c) >= 199 else c[0]; out.update(shapes=s.nshape, windows=[int(w.sum()) for w in s.win],  lost_orbits=round(float(s.lost), 3), sn=round(on[0], 2), ctrl_max=round(float(c[0]), 2), ctrl_2nd=round(float(c[1]), 2), ctrl_med=round(float(np.median(c)), 2), n_ctrl=len(c), p=round(float((1 + (c >= on[0]).sum()) / (1 + len(c))), 4), sec=round(time.time() - s.t0), limit=round(float(thr), 2))
    q = s.single(on); a, b = q.T; X, Y = s.track(on); out['r_best'] = round(25 - 2.5 * math.log10(a.sum() / b.sum()), 2) if a.sum() > 0 else None; out['sn_images'] = sorted(np.round(a / np.sqrt(np.maximum(b, 1e-9)), 1).tolist())[::-1][:6]; k = np.argsort(-np.nan_to_num(a))[:3]; keep = np.ones(len(a), bool); keep[k] = False; out['sn_without_best3'] = round(float(a[keep].sum() / math.sqrt(b[keep].sum())), 2)
    T = np.array([x['t'] for x in s.L]); out['halves'] = [round(float(a[g].sum() / math.sqrt(max(b[g].sum(), 1e-9))), 1) for g in (T < s.C.mjd0, T >= s.C.mjd0)]; out['best_orbit'] = orb(s, int(np.argmin(((s.pc[:s.nreal] - on[1][2:])**2).sum(1) + 1e9 * ~s.keep))); out['track'] = [[round(float(t), 5), round(float(m[0] + x / 3600 / math.cos(math.radians(m[1]))), 5), round(float(m[1] + y / 3600), 5)] for t, m, x, y in zip(T, s.mid, X, Y)][::max(1, len(T) // 12)]
    if truth: R, D = truth(T); ex = ((R - s.mid[:, 0] + 180) % 360 - 180) * np.cos(np.radians(s.mid[:, 1])) * 3600; ey = (D - s.mid[:, 1]) * 3600; out['miss_arcsec'] = round(float(np.median(np.hypot(X - ex, Y - ey))), 2)
    s.log(json.dumps({k: v for k, v in out.items() if k != 'track'}), flush=True)
    if plant:
        rg = np.random.default_rng(7); A0, B0 = s.A, s.B; m = max(abs(k[0]) for k in F); pos = [(i, j) for i in range(-m, m + 1) for j in range(-m, m + 1) if (i, j) != (0, 0) and (i + m) % 2 == 0 and (j + m) % 2 == 0]; rg.shuffle(pos); pos = pos[:48]; orbs = rg.choice(len(s.Xo), len(pos)); dm = np.where(np.arange(len(pos)) % 2, .7, 0.); out['planted'] = {}
        s.load([[(s.Xo[o, 0, f] + i * GRID, s.Xo[o, 1, f] + j * GRID, r + d) for o, (i, j), d in zip(orbs, pos, dm)] for f in range(len(s.L))]); G = s.search(nsh)
        for lab, d in (('V', 0.), ('V+0.7', .7)):
            res = []
            for o, k, q in zip(orbs, pos, dm):
                if q == d: X, Y = s.track(G[k]); e = np.hypot(X - s.Xo[o, 0] - k[0] * GRID, Y - s.Xo[o, 1] - k[1] * GRID); z = np.argsort(e); e = float(e[z][np.searchsorted(np.cumsum(s.W[z]), s.W.sum() / 2)]); res.append((round(G[k][0], 1), round(e, 1)))
            out['planted'][lab] = dict(r=round(r + d, 2), above_limit=int(sum(v[0] > thr for v in res)), and_right_place=int(sum(v[0] > thr and v[1] < 3 for v in res)), of=len(res), sn_median=round(float(np.median([v[0] for v in res])), 1), miss_median=round(float(np.median([v[1] for v in res])), 1), lowest=sorted(res)[:4]); s.log(no, lab, out['planted'][lab], flush=True)
        s.A, s.B = A0, B0
    out['sec'] = round(time.time() - s.t0); return out
def orb(s, k):
    for c in s.cs:
        if k < len(c.p): return {a: round(float(c.el[a][k]), 4) for a in ('a', 'e', 'i', 'r') if a in c.el}
        k -= len(c.p)
if __name__ == '__main__':
    no = sys.argv[1]; days = float(sys.argv[2]) if len(sys.argv) > 2 else 32
    if no[0] == 'K': import controls; o = main(no, days, lambda seed, n: controls.make(no, n=n, **({} if not seed else dict(cseed=seed))), lambda t: controls.truth(no, t))
    else: o = main(no, days)
    os.makedirs(S + 'res', exist_ok=True); json.dump(o, open(f'{S}res/{no}_{int(days)}.json', 'w')); print(json.dumps(o))
