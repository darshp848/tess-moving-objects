"""Test 23: background fit with the track's own footprint left out. python -m methods.leaveout"""
import search, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import clean, prf, known, geom
from search.clib import crms
H = 80


def basis(X, t, cfg, tn):
    """The two passes of clean.block, returning the orthonormal basis, time weights, data and pixel noise."""
    T = len(X); s = (np.maximum(tn, 1e-3) / np.median(tn)).astype('f4'); X = X - np.median(X[::3], 0); mad = crms
    for it in range(2):
        w = 1 / s; Q = np.linalg.qr(clean.splines(t, cfg['knot']).astype('f4') * w[:, None])[0]; Y = X * w[:, None]; Z = Y - Q @ (Q.T @ Y); sg = np.maximum(mad(Z, 0), 1e-3); Z = np.clip(Z / sg, -4, 4); U = np.linalg.eigh(Z @ Z.T)[1][:, -cfg['npc']:]; Q = np.linalg.qr(np.c_[Q, U])[0]
        Z = Y - Q @ (Q.T @ Y); sg = np.maximum(mad(Z, 0), 1e-3); Y2 = Y - Z + np.clip(Z, -3.5 * sg, 3.5 * sg); Z = Y - Q @ (Q.T @ Y2); sg = np.maximum(mad(Z, 0), 1e-3); h = (Q * Q).sum(1); f = np.maximum(mad(Z / sg, 1), 1e-2) / np.sqrt(np.maximum(1 - h, .05))
        if it == 0: s = s * f; s = np.maximum(s / np.median(s), .6).astype('f4')
    s2 = s * f; s2 = np.maximum(s2, .6 * np.median(s2)); s2[h > .5] = 1e3; return Q, w, Y, Y2, np.maximum(sg, .6 * np.percentile(sg, 20)), s2


def one(a):
    name, d, tr = a; cfg = clean.CFG['slow']; meta = json.load(open(d + '/meta.json')); bins = clean.groups(meta, 3); b = meta['bins']; t0 = np.array([q['btjd'] for q in b]); ix = np.array([q['bin'] for q in b]); tn = np.array([q['noise'] for q in b]); t = np.array([t0[g].mean() for g in bins]); nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins])
    x, y = np.interp(t, tr[:, 0], tr[:, 1]), np.interp(t, tr[:, 0], tr[:, 2]); cx, cy = [int(np.clip(round(v.mean()), H, 2047 - H)) for v in (x, y)]; C = np.load(d + '/cube.npy', mmap_mode='r')[:, cy - H:cy + H, cx - H:cx + H].astype('f4')[ix]; F = np.stack([C[g].mean(0) for g in bins]); T = len(t); Q, w, Y, Y2, sg, s2 = basis(F.reshape(T, -1), t, cfg, nz)
    R = ((Y - Q @ (Q.T @ Y2)) / w[:, None]); sd = sg[None] * s2[:, None]; r_ = np.clip(R / sd, -5, 5); G = T // 8; q = r_[:G * 8].reshape(G, 8, -1); rho = np.maximum(1, 8 * np.median(q.mean(1)**2, 0) / .455 / np.maximum(np.median(r_**2, 0) / .455, .05) / 1.6); sd = sd * np.sqrt(rho); K = prf.kernel(prf.model(meta['sector'], meta['cam'], meta['ccd'], cx, cy), 3); yy, xx = np.mgrid[:2 * H, :2 * H]; rng = np.random.default_rng(0); out = []
    off = [(0., 0.)]
    while len(off) < 401:
        o = rng.uniform(-60, 60, 2)
        if np.hypot(*o) > 9: off.append(tuple(o))
    for ox, oy in off:
        X, Yy = x - cx + H + ox, y - cy + H + oy; ns = nl = ds = 0.; M = {}; W = {}
        for k in range(T):
            iu, iv = int(round(X[k])), int(round(Yy[k]))
            if not (4 <= iu < 2 * H - 4 and 4 <= iv < 2 * H - 4) or s2[k] > 100: continue
            for dy in range(-3, 4):
                for dx in range(-3, 4): p = (iv + dy) * 2 * H + iu + dx; M.setdefault(p, []).append(k); W[p, k] = K[dy + 3, dx + 3]
        for p, ks in M.items():
            near = np.hypot(X - p % (2 * H), Yy - p // (2 * H)) < 2.5; use = ~near
            c = Q.T @ Y2[:, p]
            if near.any() and use.sum() > 60:       # normal equations without the footprint bins
                A = np.eye(Q.shape[1]) - Q[near].T @ Q[near]; c2 = np.linalg.solve(A + 1e-4 * np.eye(len(A)), c - Q[near].T @ Y2[near, p])
            else: c2 = c
            for k in ks:
                v = sd[k, p]**2; g = W[p, k]; lim = 5 * sd[k, p]; a = (Y[k, p] - Q[k] @ c) / w[k]; e = (Y[k, p] - Q[k] @ c2) / w[k]; ns += g * np.clip(a, -lim, lim) / v; nl += g * np.clip(e, -lim, lim) / v; ds += g * g / v
        out.append((ns / np.sqrt(max(ds, 1e-9)), nl / np.sqrt(max(ds, 1e-9)), ds))
    O = np.array(out); k = O[1:, 2] > .4 * np.median(O[1:, 2]); r = [name]
    for j in (0, 1): n = O[1:, j][k]; m = np.median(n); u = 1.4826 * np.median(abs(n - m)); z = (O[0, j] - m) / u; r += [round(float(z), 2), round(float((n >= O[0, j]).mean()), 4), round(float(u), 2), round(float(((n - m) / u > 4).mean()), 4)]
    return r


if __name__ == '__main__':
    d = 'data/s0019_1_4'; K = known.load_known(19, 1, 4); J = [(o['name'], d, np.array(o['track'], float)) for o in K for n in ('2003 YO179', '2003 UP292', '2024 XX49', '2018 RW137', '2010 WD81', 'Chaos', '2003 VS2') if n in o['name']]
    h = min((h for v in json.load(open(d + '/peaks_slow_fwd.json')).values() for h in v['hits']), key=lambda h: np.hypot(h['x'] - 72, h['y'] - 1900)); from methods import forced_test as ft; F = ft.field(19, 1, 4); T = geom.Tile(F.w, h['tx'] + 128, h['ty'] + 128, F.t, F.obs, F.tref); q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; J.append(('peak 4', d, np.c_[F.t, q])); print('object: S z, share of displaced as high, noise, share beyond 4 | L the same')
    with ProcessPoolExecutor(4) as p:
        R = list(p.map(one, J))
    for r in R: print(r)
    print('median z', np.median([r[1] for r in R]), np.median([r[5] for r in R]), 'median ratio', np.median([r[5] / r[1] for r in R]))
