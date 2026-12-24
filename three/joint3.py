"""Evidence of three sectors for one first-sector peak, without asking the later sectors for a peak of their own.

table(): the allowed bound orbits of the peak: a grid in 1/distance and radial speed; for each the path in all sectors, and its
         change with the sky motion and the place in the first sector.
scan():  walk through the loose lists of both later sectors (S/N 2.5 or more per track) for pairs that lie on one allowed orbit.
refine(): best orbit by direct sums in all three sectors.
Joint S/N = sum(a_i z_i) / sqrt(sum(a_i^2)); z_i S/N in sector i, a_i S/N there of a source of fixed brightness."""
import json, numpy as np
from pathlib import Path
from numba import njit
from scipy.interpolate import CubicSpline
from search import geom, known, orbit, stack
from three.plant import Chip, FIELDS, name
CELL = 16; NN = 27; NVF = 16; MU = .15; TV = .10; TP = 2.; CF = 0.2
CAP = 7.       # the first sector counts at most this much in the joint S/N, so that a strong peak does not pass on its own


@njit(cache=True)
def _range(a, I):
    n = (len(I) - 1) // 64; lo = np.zeros(n, np.float32); hi = lo.copy()
    for c in range(n):
        if I[64 * c + 64] > I[64 * c]: q = a[I[64 * c]:I[64 * c + 64]]; lo[c] = q.min(); hi[c] = q.max()
    return lo, hi


class Sector:
    def __init__(s, f, tag=''):
        s.f = f; s.F = stack.Field(name(f), 'slow', tag); s.chip = Chip(f); s.chip.t = s.F.t; s.tref = s.F.tref; s.norm = np.load(s.F.d / f'norm_slow{tag}.npy'); s.tn = np.linspace(s.F.t[0], s.F.t[-1], NN)
        s.W = CubicSpline(s.tn, np.eye(NN))(s.F.t); s.sp = np.linspace(*s.F.cfg['rate'], 5); n = np.full((8, 8), np.nan); s.m, s.dmin, s.sd = n.copy(), n.copy(), np.full((8, 8, 5), np.nan)
        x = s.tn - s.tn.mean(); s.vfit = x / (x @ x); s.mid = CubicSpline(s.tn, np.eye(NN))(s.tref); s.g = s.F.g
        q = s.F.d / f'listmeta_slow{tag}.json'
        if q.exists():
            for o in json.load(open(q)): i = o['y0'] // 256, o['x0'] // 256; s.m[i], s.sd[i], s.dmin[i] = o['m'], o['sd'], o['dmin']
            s.cols = [np.asarray(np.load(s.F.d / f'list_slow{tag}_{c}.npy', mmap_mode='r')) for c in ('x', 'y', 'vx', 'vy', 'z', 'a')]; s.I = np.load(s.F.d / f'listidx_slow{tag}.npy'); s.ai, s.ac = _range(s.cols[5], s.I)
        else:
            for k, o in json.load(open(s.F.d / f'peaks_slow{tag}_fwd.json')).items(): x0, y0 = map(int, k.split('_')); i = y0 // 256, x0 // 256; s.m[i], s.sd[i], s.dmin[i] = o['mean'], o['sd'], o['dmin']

    def z(s, N, seg=False):
        """N (n, NN, 2) node paths -> S/N and S/N of a 1 e/s source."""
        N = np.where(np.isfinite(N).all((1, 2))[:, None, None], N, -99.); X, Y = (N[..., 0] @ s.W.T), (N[..., 1] @ s.W.T); a, b, _ = stack.score(s.F, X, Y); p = N.transpose(0, 2, 1) @ s.mid; v = np.hypot(*(N.transpose(0, 2, 1) @ s.vfit).T); p = np.nan_to_num(p, nan=-1)
        i, j = [np.clip(p[:, k] // 256, 0, 7).astype(int) for k in (1, 0)]; f = np.clip((v - s.sp[0]) / (s.sp[1] - s.sp[0]), 0, 3.999); k = f.astype(int); f = f - k; u = s.sd[i, j, k] * (1 - f) + s.sd[i, j, k + 1] * f
        w = b.sum(1); g = s.norm[np.clip(p[:, 1] // 128, 0, 15).astype(int), np.clip(p[:, 0] // 128, 0, 15).astype(int)]; ok = (w > s.dmin[i, j]) & (p > 0).all(1) & (p < 2047).all(1)
        z = np.where(ok, (a.sum(1) / np.sqrt(np.maximum(w, 1e-3)) - s.m[i, j]) / u, 0.); A = np.where(ok, np.sqrt(w * g) / u, 0.)
        return (z, A, a / np.sqrt(np.maximum(b, 1e-3)) / u[:, None], b) if seg else (z, A)


def table(S, h, nd=100, nv=11):
    """S: the three sectors. h: first-sector peak."""
    A = S[0]; M = orbit.Model(A.F, h['x'], h['y'], register=False); Q = orbit.hit_path(A.F, h); lo, hi = A.F.cfg['delta']; tile = geom.Tile(A.F.w, h['x'], h['y'], A.F.t, A.F.obs, A.F.tref)
    def at(ld):      # best motion for each distance; escape speed squared; is it a bound forward orbit (10% room for the error of the motion)?
        p0, _ = M.match(Q, ld, np.zeros(len(ld))); X, V = M.state(p0); u = X - M.R0; u /= np.linalg.norm(u, axis=1)[:, None]; vv = 2 * geom.GM / np.linalg.norm(X, axis=1); vrad = (V * u).sum(1); return vv, vrad, (V * V).sum(1) - vrad**2, V @ tile.east
    g = -np.log(np.linspace(1 / (hi * 1.2), 1 / (lo * .85), 400)); vv, vrad, vt2, ve = at(g); k = np.where((vt2 < 1.1 * vv) & (ve > -.1 * np.sqrt(vv)))[0]
    if not len(k): return None
    ld = -np.log(np.linspace(np.exp(-g[max(k[0] - 1, 0)]), np.exp(-g[min(k[-1] + 1, 399)]), nd)); d = np.exp(ld); vv, vrad, vt2, ve = at(ld); ok = (vt2 < 1.15 * vv) & (ve > -.12 * np.sqrt(vv))
    f = np.linspace(-.97, .97, nv); vmax = np.sqrt(np.maximum(vv * .97 - vt2, .01 * vv)); L = np.repeat(ld, nv); G = ((f[None] * vmax[:, None] - vrad[:, None]) / d[:, None]).ravel(); p, _ = M.match(Q, L, G)
    J = np.linalg.inv(M.co[1:3] * 100); dm = .05; dp = 1.; E = [p]
    for k, s in ((2, dm), (2, dm), (0, dp), (0, dp)): q = p.copy(); q[:, k:k + 2] += J[(len(E) - 1) % 2] * s; E.append(q)
    B = np.concatenate(E); fr = {a: getattr(M, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}; K = orbit.pack(fr, B, np.zeros(len(B))); ch = [s.chip for s in S[1:]]; orb = orbit.Orbits(K['bary'], K['jd'], min(s.F.t[0] for s in S) + 2456990, max(s.F.t[-1] for s in S) + 2457010, h=8.)
    n = len(p); T = dict(J=J, east=tile.east, ok=ok, d=d, f=f, L=[], h=h, p=p, frame=fr)
    pa = CubicSpline(A.F.t, M.path(B), axis=1)(A.tn)
    for k, s in enumerate(S):
        Y = pa if k == 0 else s.chip.nodes(orb, s.tn); Y = Y.reshape(5, nd, nv, NN, 2); T['L'].append(np.concatenate([Y[:1], (Y[1:3] - Y[:1]) / dm, (Y[3:5] - Y[:1]) / dp]))
    # first-sector S/N over distance and motion
    ks = np.arange(0, nd, 6); g = np.linspace(-MU, MU, 13); gx, gy = [a.ravel() for a in np.meshgrid(g, g, indexing='ij')]; b = T['L'][0][:, ks, nv // 2]; Z = []
    for ox in (-.6, 0, .6):
        for oy in (-.6, 0, .6):
            N = b[0][:, None] + b[1][:, None] * gx[None, :, None, None] + b[2][:, None] * gy[None, :, None, None] + b[3][:, None] * ox + b[4][:, None] * oy; z, a = A.z(N.reshape(-1, NN, 2)); Z.append(z)
    q = np.array(Z); sc = h['z'] / h['z0loc'] if 'z0loc' in h else 1.; T['scale'] = sc; T['z19'] = (q.max(0) * sc).reshape(len(ks), 13, 13).astype('f4'); T['a19'] = a.reshape(len(ks), 13, 13).astype('f4') * sc; T['ks'] = 6; T['cap'] = min(1., CAP / h['z'])
    # numbers for the scan: place and speed at the later sectors, radial speed on NVF steps
    fi = np.linspace(-.97, .97, NVF); i = np.clip(np.searchsorted(f, fi) - 1, 0, nv - 2); w = (fi - f[i]) / (f[1] - f[0]); up = lambda a: a[:, i] * (1 - w[None, :, None]) + a[:, i + 1] * w[None, :, None]; T['scan'] = []
    for s, Y in zip(S[1:], T['L'][1:]): P = [up(np.tensordot(y, s.mid, (2, 0))) for y in Y[:3]]; v = up(np.tensordot(Y[0], s.vfit, (2, 0))); T['scan'].append([np.ascontiguousarray(np.stack(P, 2)), np.ascontiguousarray(v)])       # P (nd, nv, 3, 2)
    return T


@njit(cache=True, fastmath=True)
def _cells(P, ok, mu, C):
    """For each cell of 16 px in sector 2: the orbits of the grid that can reach it with a motion change below mu."""
    nd, nv = P.shape[:2]; cnt = np.zeros(128 * 128 + 1, np.int64); store = [(0, 0)]; store.clear()
    for ps in range(2):
        if ps == 1: off = np.cumsum(cnt); lst = np.empty(off[-1], np.int32); pos = off.copy()
        for i in range(nd):
            if not ok[i]: continue
            for k in range(nv):
                x, y = P[i, k, 0]; a, b = P[i, k, 1]; c, d = P[i, k, 2]
                if not (abs(x) < 6000 and abs(y) < 6000): continue
                rx, ry = mu * np.hypot(a, c) + C, mu * np.hypot(b, d) + C; det = a * d - b * c
                for cy in range(max(0, int((y - ry) // C)), min(127, int((y + ry) // C)) + 1):
                    for cx in range(max(0, int((x - rx) // C)), min(127, int((x + rx) // C)) + 1):
                        ux, uy = (cx + .5) * C - x, (cy + .5) * C - y; m = (ux * d - uy * c) / det; n = (uy * a - ux * b) / det
                        if m * m + n * n > (mu + .012)**2: continue
                        q = cy * 128 + cx
                        if ps == 0: cnt[q + 1] += 1
                        else: lst[pos[q]] = i * nv + k; pos[q] += 1
    return off, lst


@njit(cache=True, fastmath=True)
def _scan(off, lst, P2, V2, P3, V3, z19, a19, ks, ex, ey, evx, evy, ez, ea, I2, gx, gy, gvx, gvy, gz, ga, I3, ai, ac, o2, o3, mu, tv, tp, zmin, zs, zf, cf, C, top, cap):
    nv = P2.shape[1]; out = np.zeros((top, 8)); nout = 0; npair = 0; hw = (z19.shape[1] - 1) // 2; st = mu / hw; run = np.zeros((nv * P2.shape[0], 2), np.int64); rf = np.zeros((nv * P2.shape[0], 9)); best = np.zeros(8)
    for c in range(128 * 128):
        if off[c + 1] == off[c]: continue
        # cell c in the frame of the prediction = cell shifted by o2 cells on the chip
        cy, cx = c // 128 + o2[1], c % 128 + o2[0]
        if cx < 0 or cy < 0 or cx > 127 or cy > 127: continue
        q = cy * 128 + cx; vx0 = vy0 = 1e9; vx1 = vy1 = -1e9
        for l in range(off[c], off[c + 1]):
            i, k = lst[l] // nv, lst[l] % nv; a, b = V2[i, k]; vx0 = min(vx0, a); vx1 = max(vx1, a); vy0 = min(vy0, b); vy1 = max(vy1, b)
        g = tv + mu
        l = off[c]; nb = 0        # runs of nodes with the same distance
        while l < off[c + 1]:
            i = lst[l] // nv; j = l + 1
            while j < off[c + 1] and lst[j] // nv == i: j += 1
            m_ = (l + j - 1) // 2; run[nb, 0] = l; run[nb, 1] = j; k = lst[m_] % nv; a, b = P2[i, k, 1]; cc, d = P2[i, k, 2]; det = a * d - b * cc; rf[nb, 0] = P2[i, k, 0, 0]; rf[nb, 1] = P2[i, k, 0, 1]; rf[nb, 2] = d / det; rf[nb, 3] = -cc / det; rf[nb, 4] = -b / det; rf[nb, 5] = a / det; rf[nb, 6] = V2[i, k, 0]; rf[nb, 7] = V2[i, k, 1]; sp = 0.
            for t in (l, j - 1):
                k = lst[t] % nv; ux, uy = P2[i, k, 0, 0] - rf[nb, 0], P2[i, k, 0, 1] - rf[nb, 1]; m, n = -(ux * rf[nb, 2] + uy * rf[nb, 3]), -(ux * rf[nb, 4] + uy * rf[nb, 5]); sp = max(sp, np.hypot(V2[i, k, 0] + m - rf[nb, 6], V2[i, k, 1] + n - rf[nb, 7]))
            rf[nb, 8] = (tv + sp + .01)**2; nb += 1; l = j
        for eb in range(max(0, int((vx0 - g + 6.4) / .2)), min(63, int((vx1 + g + 6.4) / .2)) + 1):
          for e in range(I2[64 * q + eb], I2[64 * q + eb + 1]):
            if ez[e] < zs: break
            if evx[e] < vx0 - g or evx[e] > vx1 + g or evy[e] < vy0 - g or evy[e] > vy1 + g: continue
            X, Y = ex[e] - o2[0] * C, ey[e] - o2[1] * C; best[:] = 0
            for b_ in range(nb):
              ux, uy = X - rf[b_, 0], Y - rf[b_, 1]; dx, dy = rf[b_, 6] + ux * rf[b_, 2] + uy * rf[b_, 3] - evx[e], rf[b_, 7] + ux * rf[b_, 4] + uy * rf[b_, 5] - evy[e]
              if dx * dx + dy * dy > rf[b_, 8]: continue
              for l in range(run[b_, 0], run[b_, 1]):
                i, k = lst[l] // nv, lst[l] % nv; ux, uy = X - P2[i, k, 0, 0], Y - P2[i, k, 0, 1]; a, b = P2[i, k, 1]; cc, d = P2[i, k, 2]; det = a * d - b * cc; m = (ux * d - uy * cc) / det; n = (uy * a - ux * b) / det
                if m * m + n * n > mu * mu: continue
                dx, dy = V2[i, k, 0] + m - evx[e], V2[i, k, 1] + n - evy[e]
                if dx * dx + dy * dy > tv * tv: continue
                kk = min(int(i / ks + .5), z19.shape[0] - 1); im, jn = int(m / st + hw + .5), int(n / st + hw + .5); z1 = z19[kk, im, jn]; a1 = a19[kk, im, jn]
                if z1 < 3: continue
                x3 = P3[i, k, 0, 0] + m * P3[i, k, 1, 0] + n * P3[i, k, 2, 0] + o3[0] * C; y3 = P3[i, k, 0, 1] + m * P3[i, k, 1, 1] + n * P3[i, k, 2, 1] + o3[1] * C
                if not (0 <= x3 < 2047 and 0 <= y3 < 2047): continue
                low = max(zmin, best[0]); w1, w2 = V3[i, k, 0] + m, V3[i, k, 1] + n; fix = a1 * z1 * cap + ea[e] * ez[e]; s12 = a1 * a1 + ea[e]**2; b0 = max(0, int((w1 - tv + 6.4) / .2)); b1 = min(63, int((w1 + tv + 6.4) / .2))
                for qy in range(max(0, int((y3 - tp) // C)), min(127, int((y3 + tp) // C)) + 1):
                    for qx in range(max(0, int((x3 - tp) // C)), min(127, int((x3 + tp) // C)) + 1):
                        r = qy * 128 + qx
                        for tb in range(b0, b1 + 1):
                          for t in range(I3[64 * r + tb], I3[64 * r + tb + 1]):
                            if gz[t] < zf or fix + ac[r] * gz[t] < low * np.sqrt(s12 + ai[r]**2): break         # strongest first: no later entry can reach the line
                            if abs(gx[t] - x3) > tp or abs(gy[t] - y3) > tp: continue
                            dx, dy = gvx[t] - w1, gvy[t] - w2
                            if dx * dx + dy * dy > tv * tv: continue
                            sa = a1 * a1 + ea[e]**2 + ga[t]**2; zu = (a1 * z1 + ea[e] * ez[e] + ga[t] * gz[t]) / np.sqrt(sa); zj = zu - a1 * z1 * (1 - cap) / np.sqrt(sa); npair += 1
                            if zj < zmin or zj <= best[0]: continue
                            fl = zu / np.sqrt(sa); c2 = 0.
                            for z, a_ in ((z1, a1), (ez[e], ea[e]), (gz[t], ga[t])): c2 += (z - a_ * fl)**2 / (1 + (cf * a_ * fl)**2)
                            if c2 > 20: continue
                            best[0] = zj; best[1] = i; best[2] = k; best[3] = m; best[4] = n; best[5] = z1; best[6] = ez[e]; best[7] = gz[t]
            if best[0] > 0:
                # keep the best `top`, one per orbit neighbourhood
                w = -1; dup = -1
                for j in range(nout):
                    if abs(out[j, 1] - best[1]) <= 2 and abs(out[j, 3] - best[3]) < .02 and abs(out[j, 4] - best[4]) < .02: dup = j; break
                if dup >= 0:
                    if best[0] > out[dup, 0]: out[dup] = best
                elif nout < top: out[nout] = best; nout += 1
                else:
                    w = np.argmin(out[:, 0])
                    if best[0] > out[w, 0]: out[w] = best
    return out[:nout], npair


def cells(T): return [_cells(p[0], T['ok'], MU, CELL) for p in T['scan']]


def scan(S, T, ce, o2=(0, 0), o3=(0, 0), zmin=8.2, zf=2.8, zs=3.4, top=30):
    """Offsets o2, o3 in cells of 16 px. Two passes: from every entry with S/N zs or more in one later sector to entries of zf or
    more in the other, and the other way round. A pair with both below zs cannot reach 8.2 with equal weights (first sector capped at 7)."""
    out, n = [], 0; o = [np.array(o2), np.array(o3)]
    for a, b in ((0, 1), (1, 0)):
        (P2, V2), (P3, V3) = T['scan'][a], T['scan'][b]; A, B = S[1 + a], S[1 + b]; r, k = _scan(*ce[a], P2, V2, P3, V3, T['z19'], T['a19'], T['ks'], *A.cols, A.I, *B.cols, B.I, B.ai, B.ac, o[a], o[b], MU, TV, TP, zmin, zs, zf, CF, CELL, top, T['cap']); n += k
        if a: r[:, [6, 7]] = r[:, [7, 6]]
        out += list(r)
    out = np.array(out).reshape(-1, 8); out = out[np.argsort(-out[:, 0])]; keep = []
    for q in out:      # both passes find the same pairs
        if not any(abs(q[1] - k[1]) <= 1 and abs(q[2] - k[2]) <= 2 and np.hypot(*(q[3:5] - k[3:5])) < .01 for k in keep): keep.append(q)
    return np.array(keep).reshape(-1, 8), n


def node(T, C, k):
    """Node paths of sector k for refined parameters C (n, 6): distance index, radial index, mu x, mu y, dx, dy."""
    L = T['L'][k]; nd, nv = L.shape[1:3]; i = np.clip(C[:, 0].astype(int), 0, nd - 2); j = np.clip(C[:, 1].astype(int), 0, nv - 2); f = (C[:, 0] - i)[:, None, None]; g = (C[:, 1] - j)[:, None, None]
    bl = lambda a: (1 - f) * ((1 - g) * a[i, j] + g * a[i, j + 1]) + f * ((1 - g) * a[i + 1, j] + g * a[i + 1, j + 1]); return bl(L[0]) + sum(bl(L[q]) * C[:, q + 1, None, None] for q in (1, 2, 3, 4))


def total(z, a):
    sa = np.sqrt((a * a).sum(0)); zj = (a * z).sum(0) / np.maximum(sa, 1e-9); f = zj / np.maximum(sa, 1e-9); return zj, ((z - a * f)**2 / (1 + (CF * a * f)**2)).sum(0)


def refine(S, T, c, o2=(0, 0), o3=(0, 0), quit=((3, 6.8), (6, 7.8))):
    """c: one row of scan(). Returns dict with joint S/N, S/N of each sector, chi2 of equal brightness (2 dof)."""
    off = [np.zeros(2), np.array(o2) * CELL, np.array(o3) * CELL]; nd, nv = T['L'][0].shape[1:3]; ok = T['ok']
    def ev(C):
        z, a = [], []
        for k, s in enumerate(S): q, w = s.z(node(T, C, k) + off[k]); sc = T['scale'] if k == 0 else 1.; z.append(q * sc); a.append(w * sc)
        z, a = np.array(z), np.array(a); zj, c2 = total(z, a); zj = zj - a[0] * z[0] * (1 - T['cap']) / np.sqrt(np.maximum((a * a).sum(0), 1e-9)); bad = (C[:, 0] < 0) | (C[:, 0] > nd - 1) | (C[:, 1] < 0) | (C[:, 1] > nv - 1) | (np.hypot(C[:, 2], C[:, 3]) > 1.2 * MU) | (np.abs(C[:, 4:]).max(1) > 1.5) | ~ok[np.clip(np.rint(C[:, 0]).astype(int), 0, nd - 1)] | (a == 0).any(0)
        return np.where(bad, -9, zj), z, a, c2
    best = None
    for start in ((0., 0.), ):
        cur = np.array([c[1], c[2] * (nv - 1) / (NVF - 1), c[3], c[4], *start]); step = np.array([1., 1., .002, .002, .5, .5]); v, z, a, c2 = ev(cur[None]); b = [v[0], z[:, 0], a[:, 0], c2[0]]
        for it in range(40):
            D = np.concatenate([np.eye(6), [[1, 0, x, y, 0, 0] for x, y in _comp(T, cur)], [[0, 1, x, y, 0, 0] for x, y in _comp(T, cur, 1)]]); C = np.concatenate([cur + D * step_(step, D), cur - D * step_(step, D)]); v, z, a, c2 = ev(C); k = v.argmax()
            if v[k] > b[0] + 1e-3: cur = C[k]; b = [v[k], z[:, k], a[:, k], c2[k]]
            else: step = step / 2
            if step[4] < .06 or any(it == i and b[0] < q for i, q in quit): break
        if best is None or b[0] > best[0][0]: best = b, cur
    b, cur = best; return dict(zj=float(b[0]), z=[float(v) for v in b[1]], a=[float(v) for v in b[2]], chi=float(b[3]), par=cur.tolist(), pre=float(c[0]))


def bound(T, r):
    """Energy over that of escape (bound below 1) and forward speed over escape speed, for a refined result."""
    M = orbit.Model.__new__(orbit.Model); M.__dict__.update(T['frame']); c = r['par']; nd, nv = len(T['d']), len(T['f']); p = T['p'].reshape(nd, nv, 6); i, j = min(int(c[0]), nd - 2), min(int(c[1]), nv - 2); f, g = c[0] - i, c[1] - j
    q = (1 - f) * ((1 - g) * p[i, j] + g * p[i, j + 1]) + f * ((1 - g) * p[i + 1, j] + g * p[i + 1, j + 1]); q = q.copy(); q[2:4] += T['J'] @ np.array(c[2:4]); X, V = M.state(q[None]); vv = 2 * geom.GM / np.linalg.norm(X); K = orbit.pack(T['frame'], q[None], np.zeros(1))
    return float((V @ V.T)[0, 0] / vv), float(V[0] @ T['east'] / np.sqrt(vv)), {k: round(float(v[0]), 3) for k, v in K['el'].items()}


def _comp(T, cur, ax=0):
    """Motion change that keeps the place in sector 2 when the distance (ax 0) or radial (ax 1) index grows by one."""
    P = T['L'][1][..., NN // 2, :]; nd, nv = P.shape[1:3]; i = int(np.clip(cur[0], 0, nd - 2)); j = int(np.clip(cur[1], 0, nv - 2)); d = (P[0, i + 1, j] if ax == 0 else P[0, i, j + 1]) - P[0, i, j]; return [-np.linalg.solve(P[1:3, i, j].T, d)]


def step_(step, D):
    """Combined moves scale as a whole with the step of their index."""
    s = np.tile(step, (len(D), 1)); s[6:, 2:4] = np.where(D[6:, :1] != 0, step[0], step[1]); return s


def describe(S, T, r):
    """Orbit and places for a refined result."""
    c = np.array([r['par']]); out = []
    for k, s in enumerate(S): N = node(T, c, k); out.append(dict(sector=s.f[0], xy=[round(float(v), 1) for v in (N.transpose(0, 2, 1) @ s.mid)[0]], v=[round(float(v), 3) for v in (N.transpose(0, 2, 1) @ s.vfit)[0]], z=round(r['z'][k], 2)))
    d = np.interp(c[0, 0], np.arange(len(T['d'])), T['d']); return dict(delta=round(float(d), 1), places=out)
