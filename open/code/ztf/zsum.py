"""Sum of ZTF difference images along every orbit of the cloud. python zsum.py C16 [DAYS]
1. Every cutout is weighted by its local noise, convolved with its own PSF (numerator A, denominator B), put on a 1 arcsec grid around the middle of the cloud.
2. Every track is written as place at mid-sector plus five numbers times fixed shapes.
3. The search starts with the images near mid-sector (all tracks of the cloud about 1.8 arcsec apart); for the cloud and for equal clouds shifted on a 22 arcsec grid the best 200 trials grow outward to all images, with new tracks of the cloud around each at every step.
4. Planted stars: own PSF, at random orbits of the cloud, each in one of the shifted regions, brightness from TESS and 0.7 mag fainter, put in the raw cutouts. Found: refined S/N above the limit (p < 0.01: above every clean region when there are fewer than 199) within 3 arcsec of the planted path."""
import sys, os, json, time, math, warnings, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, shift, uniform_filter; from scipy.signal import fftconvolve; from scipy.spatial import cKDTree
from numba import njit, get_num_threads
warnings.filterwarnings('ignore'); S = os.environ['S'] + '/ztf/'; COL = dict(zg=.7, zr=0., zi=-.2); GRID = 22; CAP = .15; DENSE = int(os.environ.get('DENSE', 60000)); MAXIM = int(os.environ.get('MAXIM', 60)); TOL = 4.; WIDE = 0.; NPL = 20; STARS = not os.environ.get('NOSTARS')
def exp_sn(m, b): return float(10**(-.4 * (m - 25)) * np.sqrt(np.median(b[b > 0])))
def maps(f, r, plants=None, rmag=21.5, keep=None):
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
    if WIDE: Q = np.pad(psf, int(2 * WIDE)); psf = gaussian_filter(Q, WIDE / 2.355 / 1.01)          # filter for spread-out light
    k = psf[::-1, ::-1]; g = 10**(.4 * (zp - 25 - COL[r['f']])); g_ = g; a = g * fftconvolve(d * w, k, 'same'); b = g * g * np.clip(fftconvolve(w, k * k, 'same'), 0, None); mb = np.median(b[~bad]); e = b < .4 * mb; a[e] = 0; b[e] = 0
    m5 = 25 - 2.5 * math.log10(5 / math.sqrt(mb))
    if not 18.5 < m5 < 22.3: return 'depth %.1f' % m5
    n = np.arange(-half, half + 1.); E, N = np.meshgrid(n, n); X = cx[0] + cx[1] * E + cx[2] * N; Y = cy[0] + cy[1] * E + cy[2] * N
    a, b = [map_coordinates(q, [Y, X], order=1, cval=0).astype('f4') for q in (a, b)]; g = b > 0; v = a[g] / np.sqrt(b[g])
    if g.mean() < .3: return 'mostly masked'
    n = max(1.4826 * np.median(np.abs(v)), .8)
    if n > 1.8: return 'residuals %.1f' % n
    v = np.where(g, a / np.sqrt(np.where(g, b, 1)), 0); q = np.sqrt(np.maximum(uniform_filter(np.clip(v, -4 * n, 4 * n)**2, 61), 0) / np.maximum(uniform_filter(g.astype(float), 61), .05)); q = np.maximum(q, n).astype('f4')          # where star residuals raise the scatter, the weight goes down
    if keep is not None: keep.update(w=w.astype('f2') if w.max() < 6e4 and w[w > 0].min() > 1e-4 else w.astype('f4'), k=k.astype('f4'), g=g_, nq=(n * q if np.ndim(q) == 0 else q).astype('f2'), n=n, cx=cx, cy=cy, lim=max(3.5, exp_sn(rmag, b / (q * q)) + 2), zp=zp, col=COL[r['f']], psf=psf)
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
@njit(fastmath=True, cache=True)
def fast(AB, off, X, Y):
    """As fine, image by image (stays in the cache). AB: numerator and denominator side by side."""
    T, F = X.shape; o = np.zeros((T, 2), np.float32)
    for f in range(F):
        H = off[f, 1]; W = 2 * H + 1; k0 = off[f, 0]
        for t in range(T):
            x = X[t, f] + H; y = Y[t, f] + H
            if not (x >= 0 and y >= 0 and x < 2 * H and y < 2 * H): continue
            i = int(x); j = int(y); u = x - i; v = y - j; k = k0 + j * W + i; a = (1 - u) * (1 - v); b = u * (1 - v); c = (1 - u) * v; d = u * v
            for q in range(2): o[t, q] += AB[k, q] * a + AB[k + 1, q] * b + AB[k + W, q] * c + AB[k + W + 1, q] * d
    return o
def lay(M): off = np.zeros((len(M), 2), np.int64); off[:, 1] = [m.shape[0] // 2 for m in M]; off[1:, 0] = np.cumsum([m.size for m in M])[:-1]; return np.concatenate([m.ravel() for m in M]), off
class Run:
    lost = 0.; nshape = 0
    def __init__(s, no, days=32, make=None, pool=5, shapes=None, log=print):
        import cloud; s.no = no; s.log = log; L = json.load(open(f'{S}cut/{no}/list.json')); s.f = {}; s.t0 = time.time()
        mk = make or (lambda seed, n: cloud.Cloud(no, n=n, seed=seed)); C = mk(0, 3000); s.C = C; L = [r for r in L if abs(r['t'] - C.mjd0) <= days and os.path.exists(f"{S}cut/{no}/{r['name']}.npz")]; s.skip = {}; L = sorted(sorted(L, key=lambda r: -r['w'])[:MAXIM], key=lambda r: r['t'])          # memory: at most MAXIM images, those with the most weight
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
        A, B, K, KK = [], [], [], []
        for i, r in enumerate(s.L):
            K_ = {}; q = maps(s.p(r), r, None if plants is None else plants[i], s.V - .2, keep=K_)
            if isinstance(q, str): s.skip[q.split()[0]] = s.skip.get(q.split()[0], 0) + 1; continue
            A.append(q[0]); B.append(q[1]); K.append(r); KK.append(K_)
        if plants is not None: assert len(K) == len(s.L); 
        s.L = K; s.aux = KK; W = np.array([b[b.shape[0] // 2 - 100:b.shape[0] // 2 + 101:7, ::7].mean() for b in B])
        if plants is None:
            s.fr = np.ones(len(W))
            for _ in range(20): w = W * s.fr; s.fr = np.minimum(1, s.fr * np.minimum(1, CAP * w.sum() / w)) if len(W) > 7 else s.fr
            s.W = W * s.fr
        s.A = [a * f for a, f in zip(A, s.fr)]; s.B = [b * f for b, f in zip(B, s.fr)]; s.lim = None
    def patch(s, px, py, mag):
        """Adds one star in the raw cutouts and puts the new filtered values within 9 arcsec of it into the maps."""
        s.old = []
        for f, r in enumerate(s.L):
            H = s.half[f]; x, y = int(round(px[f])) + H, int(round(py[f])) + H
            if not (12 < x < 2 * H - 12 and 12 < y < 2 * H - 12): continue
            u = s.aux[f]; P = u['psf'].shape[0] // 2; X = u['cx'] @ [1, px[f], py[f]]; Y = u['cy'] @ [1, px[f], py[f]]; ix, iy = int(round(X)), int(round(Y)); m = P + 12; hh, ww = u['w'].shape
            if not (m < ix < ww - m - 1 and m < iy < hh - m - 1): continue
            st = np.zeros((2 * m + 1, 2 * m + 1)); st[12:-12, 12:-12] = 10**(-.4 * (mag + u['col'] - u['zp'])) * shift(u['psf'], (Y - iy, X - ix), order=3); a = u['g'] * fftconvolve(st * u['w'][iy - m:iy + m + 1, ix - m:ix + m + 1], u['k'], 'same'); n_ = np.arange(-9, 10.); E, N = np.meshgrid(n_ + x - H, n_ + y - H)
            Xg = u['cx'][0] + u['cx'][1] * E + u['cx'][2] * N - ix + m; Yg = u['cy'][0] + u['cy'][1] * E + u['cy'][2] * N - iy + m; w = np.s_[y - 9:y + 10, x - 9:x + 10]; q = map_coordinates(a, [Yg, Xg], order=1) / u['nq'][w]**2; b = s.B[f][w]; q = np.where(b > 0, q, 0); s.old.append((f, w, s.A[f][w].copy())); t = s.A[f][w] + q * s.fr[f]; top = u['lim'] * np.sqrt(b * s.fr[f]); s.A[f][w] = np.clip(t, -np.maximum(top, np.abs(s.A[f][w])), top)
    def unpatch(s):
        for f, w, a in s.old: s.A[f][w] = a
    def prep(s):
        """Linear form of the cloud: track = place at mid-sector + 5 numbers times fixed shapes (exact to 0.1 arcsec), and the windows of the growing search."""
        s.pc = s.pc[:, :5]; F = len(s.L); M = s.sh.reshape(len(s.sh), -1); s.shm = M.mean(0); p0 = s.pc.mean(0); s.pc = s.pc - p0; g = np.random.default_rng(3).choice(len(M), 20000); Gc = np.linalg.lstsq(s.pc[g], M[g] - s.shm, rcond=None)[0]; s.G = np.zeros((7, 2 * F)); s.G[0, :F] = 1; s.G[1, F:] = 1; s.G[2:] = Gc; s.linerr = float(np.percentile(np.abs(s.pc[g] @ Gc + s.shm - M[g]), 99))
        ok = np.flatnonzero(s.keep); s.tree = cKDTree(np.concatenate([s.pc[ok], s.pc[s.nreal:]])); s.sd = np.r_[0, 0, s.pc.std(0)]; dt = np.abs(np.array([r['t'] for r in s.L]) - s.C.mjd0); s.win = []
        for w in np.unique(np.ceil(dt * 2) / 2)[::-1]:          # windows shrink from all images to those near mid-sector, about 10% of the weight at a time
            g = (dt <= w) & getattr(s, 'sel', np.ones(len(dt), bool))
            if s.win and s.W[g].sum() > s.W[s.win[-1]].sum() - .08 * s.W.sum(): continue
            if g.sum() < 3 or (s.win and s.W[g].sum() < .2 * s.W[s.win[0]].sum()): break
            n, u = s.shapes(g); s.win.append(g)
            if n <= s.nsh: break
        s.win = s.win[::-1]; s.first = u; s.cells = n
    def metric(s, g): W = np.where(g, s.W, 0); W = np.tile(W / W.sum(), 2); return (s.G * W) @ s.G.T
    def shapes(s, g, cell=1.8):
        """Tracks that cover the cloud in this window, about CELL arcsec (rms) apart."""
        W = np.sqrt(np.where(g, s.W, 0)); W = np.tile(W / np.sqrt((W**2).sum()), 2); D = (s.pc @ s.G[2:]) * W; k = slice(None, None, 9); V = np.linalg.svd(D[k] - D[k].mean(0), full_matrices=False)[2][:5]; q = np.rint(D @ V.T / cell).astype(np.int32); u = np.unique(q, axis=0, return_index=True)[1]; return len(u), u
    def ev(s, A, B, off, g, th): X = th.astype('f4') @ s.Gf[:, np.r_[g, g]] + s.shm[np.r_[g, g]].astype('f4'); n = int(g.sum()); o = fast(s.AB, off[g], np.ascontiguousarray(X[:, :n]), np.ascontiguousarray(X[:, n:])); return o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9))
    def search(s, nsh=7000, inner=162, K=int(os.environ.get('KEEP', 600)), M=int(os.environ.get('KIDS', 40)), only=None, trace=None):
        """Growing search. First the images near mid-sector on a full set of tracks; the KEEP best trials of every region then grow with the window, with fresh tracks of the cloud around each."""
        s.nsh = nsh; h = inner; n = 2 * h + 1; one = list(only)[0] if only and len(only) == 1 else None; R = max(s.R0, 6.); shx = np.zeros(2, int)
        if not hasattr(s, 'win'): s.prep()
        if one is not None: h = int(R) + 3; n = 2 * h + 1; shx = np.array(one) * GRID          # one region only: small area around it
        g = s.win[0]; F = len(s.L); ix = s.first; A_, B_, sx, sy = [], [], [], []; X = s.pc[ix] @ s.G[2:] + s.shm; fit = np.ones(len(ix), bool)
        for i, j in s.blk:
            m = [f for f in range(i, j) if g[f]]
            if m: A_.append(np.pad(np.sum([s.A[f] for f in m], 0), 130)); B_.append(np.pad(np.sum([s.B[f] for f in m], 0), 130)); sx.append(X[:, m].mean(1)); sy.append(X[:, [f + F for f in m]].mean(1)); fit &= (np.abs(sx[-1]) + inner + 1 < A_[-1].shape[0] // 2) & (np.abs(sy[-1]) + inner + 1 < A_[-1].shape[0] // 2)
        A, off = lay(A_); B, _ = lay(B_); ix = ix[fit]; s.lost, s.nshape = (1 - fit.mean(), len(ix)) if one is None else (s.lost, s.nshape); NC = 10; bs = np.zeros((NC, n, n), np.float32); bt = np.zeros((NC, n, n), np.int32); SX = np.rint(np.array(sx).T[fit]).astype(np.int64); SY = np.rint(np.array(sy).T[fit]).astype(np.int64); SX += shx[0]; SY += shx[1]; pm = np.random.default_rng(5).permutation(len(ix)); ix, SX, SY = ix[pm], SX[pm], SY[pm]
        for c in range(NC): coarse(A, B, off, SX[c::NC].copy(), SY[c::NC].copy(), n, bs[c], bt[c]); bt[c] = bt[c] * NC + c          # ten groups of tracks, so that ten different ones survive at every place
        A, off = lay(s.A); B, _ = lay(s.B); s.AB = None; s.AB = np.stack([A, B], -1).astype('f4'); A = B = None; s.Gf = s.G.astype('f4'); m = int((inner - R) // GRID); yy, xx = np.mgrid[-h:h + 1, -h:h + 1]; out = {}; rg = np.random.default_rng(2); Pi = np.diag(1 / np.r_[(R / 2)**2, (R / 2)**2, np.maximum(s.sd[2:], .05)**2]); LL = [np.linalg.cholesky(np.linalg.inv(Pi + s.metric(w))) for w in s.win]          # moves that shift the window by about 1 arcsec and are free outside it
        for j in range(-m, m + 1):
            for i in range(-m, m + 1):
                if only and (i, j) not in only: continue
                d = (xx + shx[0] - i * GRID)**2 + (yy + shx[1] - j * GRID)**2 <= R * R; y, x = np.nonzero(d); y, x, q = np.tile(y, NC), np.tile(x, NC), np.repeat(np.arange(NC), len(y)); o = np.argsort(-bs[q, y, x])[:K]; th = np.c_[x[o] - h + shx[0], y[o] - h + shx[1], s.pc[ix[bt[q[o], y[o], x[o]]]]].astype(float); c = np.array([i, j]) * GRID
                for a, w in enumerate(s.win):
                    rounds = ([(LL[a - 1], 1., 2 * M, 4)] if a else []) + [(LL[a], .8, M, 1), (LL[a], .4, M, 1)] + ([(LL[a], .25, M, 1)] if a == len(s.win) - 1 else []); o = [0]; Q = np.linalg.cholesky(s.metric(w) + 1e-6 * np.eye(7))
                    for L, f, nk, top in rounds:          # every trial follows its own best child, so that a few high noise peaks do not crowd out the rest
                        new = np.concatenate([th[:, None], th[:, None] + f * (rg.normal(size=(len(th), nk, 7)) @ L.T)], 1); fl = new.reshape(-1, 7); v = s.ev(A, B, off, w, fl); v[np.hypot(fl[:, 0] - c[0], fl[:, 1] - c[1]) > R + 1] = -9; v = v.reshape(len(th), -1); k = np.argpartition(-v, top - 1, 1)[:, :top] if top > 1 else v.argmax(1)[:, None]; r0 = np.arange(len(th))[:, None]; cand = new[r0, k].reshape(-1, 7); vb = v[r0, k].ravel()
                        good = (s.tree.query(cand[:, 2:], distance_upper_bound=TOL)[0] < TOL) & (vb > 0); o = np.argsort(-vb); o = o[good[o]]
                        if not len(o): break
                        q = np.unique(np.rint(cand[o] @ Q / 1.).astype(np.int32), axis=0, return_index=True)[1]; o = o[np.sort(q)][:K * (4 if top > 1 else 1)]; th = cand[o]; vb = vb[o]
                    if not len(o): break
                    if trace is not None: e = th - trace; Q = s.metric(w); e = np.sqrt(((e @ Q) * e).sum(1)); print('   window', int(w.sum()), 'weight %.2f' % (s.W[w].sum() / s.W.sum()), 'kept', len(th), 'S/N best %.2f last %.2f true %.2f' % (vb.max(), vb.min(), s.ev(A, B, off, w, trace[None])[0]), 'nearest to truth %.2f arcsec' % e.min(), flush=True)
                out[i, j] = (float(vb[0]), th[0]) if len(o) else (0., np.r_[c, np.zeros(5)])
        return out
    def track(s, b): X = b[1] @ s.G + s.shm; return X[:len(s.L)], X[len(s.L):]
    def single(s, b): X, Y = s.track(b); return np.array([fine(s.A[i].ravel(), s.B[i].ravel(), np.array([[0, s.half[i]]]), np.array([[X[i]]], float), np.array([[Y[i]]], float))[0] for i in range(len(X))])
def rel_geo(c, t, m): ra, de = c.places(t, None); return ((ra - m[0] + 180) % 360 - 180) * np.cos(np.radians(m[1])) * 3600, (de - m[1]) * 3600
def main(no, days=32, make=None, truth=None, plant=True, nsh=int(os.environ.get('NSH', 15000))):
    s = Run(no, days, make); print(no, 'loaded %.0fs' % (time.time() - s.t0), 'images', len(s.L), 'blocks', len(s.blk), flush=True)
    if len(s.L) < 3: return dict(no=no, days=days, n=len(s.L), note='fewer than 3 usable images', skipped=s.skip)
    r = s.V - .2; W = s.W.sum(); cov = float(np.mean([(b > 0).mean() for b in s.B])); out = dict(no=no, days=days, n=len(s.L), nights=len({int(x['t']) for x in s.L}), bands={k: sum(x['f'] == k for x in s.L) for k in COL}, skipped=s.skip, blocks=len(s.blk), R=round(s.R0, 1), V=round(s.V, 2), expected_sn=round(10**(-.4 * (r - 25)) * math.sqrt(W), 1), expected_sn_07=round(10**(-.4 * (r + .7 - 25)) * math.sqrt(W), 1), good_pixels=round(cov, 2), heaviest=round(float(s.W.max() / W), 3))
    F = s.search(nsh); on = F.pop((0, 0)); Xo, Yo = s.track(on); near = sorted([(round(v[0], 2), k, round(float(np.average(np.hypot(s.track(v)[0] - Xo, s.track(v)[1] - Yo) < 2.5, weights=s.W)), 2)) for k, v in F.items()], key=lambda q: -q[0])[:8]; out['top_controls'] = near;          # S/N, shift, share of the weight on the same places as the best track
    c = np.sort([v[0] for v in F.values()])[::-1]; thr = c[max(0, math.ceil(.01 * (len(c) + 1)) - 2)] if len(c) >= 199 else c[0]; out.update(shapes=s.nshape, windows=[int(w.sum()) for w in s.win],  lost_orbits=round(float(s.lost), 3), sn=round(on[0], 2), ctrl_max=round(float(c[0]), 2), ctrl_2nd=round(float(c[1]), 2), ctrl_med=round(float(np.median(c)), 2), n_ctrl=len(c), p=round(float((1 + (c >= on[0]).sum()) / (1 + len(c))), 4), sec=round(time.time() - s.t0), limit=round(float(thr), 2))
    q = s.single(on); a, b = q.T; X, Y = s.track(on); out['r_best'] = round(25 - 2.5 * math.log10(a.sum() / b.sum()), 2) if a.sum() > 0 else None; out['sn_images'] = sorted(np.round(a / np.sqrt(np.maximum(b, 1e-9)), 1).tolist())[::-1][:6]; k = np.argsort(-np.nan_to_num(a))[:3]; keep = np.ones(len(a), bool); keep[k] = False; out['sn_without_best3'] = round(float(a[keep].sum() / math.sqrt(b[keep].sum())), 2)
    T = np.array([x['t'] for x in s.L]); out['halves'] = [round(float(a[g].sum() / math.sqrt(max(b[g].sum(), 1e-9))), 1) for g in (T < s.C.mjd0, T >= s.C.mjd0)]; out['best_orbit'] = orb(s, int(np.argmin(((s.pc[:s.nreal] - on[1][2:])**2).sum(1) + 1e9 * ~s.keep))); out['track'] = [[round(float(t), 5), round(float(m[0] + x / 3600 / math.cos(math.radians(m[1]))), 5), round(float(m[1] + y / 3600), 5)] for t, m, x, y in zip(T, s.mid, X, Y)][::max(1, len(T) // 12)]
    if truth: R, D = truth(T); ex = ((R - s.mid[:, 0] + 180) % 360 - 180) * np.cos(np.radians(s.mid[:, 1])) * 3600; ey = (D - s.mid[:, 1]) * 3600; out['miss_arcsec'] = round(float(np.median(np.hypot(X - ex, Y - ey))), 2)
    s.log(json.dumps({k: v for k, v in out.items() if k != 'track'}), flush=True)
    if plant and not os.environ.get('NOPLANT'):
        rg = np.random.default_rng(7); A0, B0 = s.A, s.B; m = max(abs(k[0]) for k in F); pos = [(i, j) for i in range(-m, m + 1) for j in range(-m, m + 1) if max(abs(i), abs(j)) > 1]; rg.shuffle(pos); pos = pos[:2 * NPL]; orbs = rg.choice(len(s.Xo), len(pos), replace=False); dm = np.where(np.arange(len(pos)) % 2, .7, 0.); out['planted'] = {}; res = {0.: [], .7: []}; far = GRID * 3
        for o, k, d in zip(orbs, pos, dm):          # one star at a time in the images: only its own patch is exchanged
            px, py = s.Xo[o, 0] + k[0] * GRID, s.Xo[o, 1] + k[1] * GRID; s.patch(px, py, r + d); G = s.search(nsh, only={k}); X, Y = s.track(G[k]); e = np.hypot(X - px, Y - py); z = np.argsort(e); e = float(e[z][np.searchsorted(np.cumsum(s.W[z]), s.W.sum() / 2)]); res[d].append((round(G[k][0], 1), round(e, 1))); s.unpatch()
        for lab, d in (('V', 0.), ('V+0.7', .7)): q = res[d]; out['planted'][lab] = dict(r=round(r + d, 2), above_limit=int(sum(v[0] > thr for v in q)), and_right_place=int(sum(v[0] > thr and v[1] < 3 for v in q)), of=len(q), sn_median=round(float(np.median([v[0] for v in q])), 1), miss_median=round(float(np.median([v[1] for v in q])), 1), lowest=sorted(q)[:4], all=sorted(q), above_true_cloud=int(sum(v[0] > on[0] and v[1] < 3 for v in q))); s.log(no, lab, out['planted'][lab], flush=True)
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
