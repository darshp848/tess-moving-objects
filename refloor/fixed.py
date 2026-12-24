"""Scores given tracks again with the filter that knows what the cleaner removed ("fixed" variant of GPT-6.3 Astra, main:
assistant/reviews-by-gpt/cloud-matched-filter.md; written anew here from the text, the original code is not in the repository).

A unit source along the track goes through the same weighted splines and components as the data: t = x - (Q Q'(x w)) / w. Score = sum(t r / sd2) / sqrt(sum(t t / sd2)),
base = the same with t = x. Both are divided by the scatter of displaced copies of the track, each with its own template.
A score at a given place is NOT a blind detection."""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import clean, prf
import json
BLK = clean.BLK


def fit(X, t, cfg, tn):
    """As clean.block, but also returns the basis Q and the weights w of the last pass."""
    T, P = X.shape; s = (np.maximum(tn, 1e-3) / np.median(tn)).astype('f4'); X = X - np.median(X[::3], 0); mad = clean.mad
    for it in range(2):
        w = 1 / s; S = clean.splines(t, cfg['knot']).astype('f4') * w[:, None]; Q = np.linalg.qr(S)[0]; Y = X * w[:, None]; Z = Y - Q @ (Q.T @ Y); sg = np.maximum(mad(Z, 0), 1e-3); Z = np.clip(Z / sg, -4, 4)
        C = Z @ Z.T; ev, U = np.linalg.eigh(C); Q = np.linalg.qr(np.c_[Q, U[:, -cfg['npc']:]])[0]; Z = Y - Q @ (Q.T @ Y); sg = np.maximum(mad(Z, 0), 1e-3); lim = 3.5 * sg; Y2 = Y - Z + np.clip(Z, -lim, lim); Z = Y - Q @ (Q.T @ Y2); sg = np.maximum(mad(Z, 0), 1e-3)
        h = (Q * Q).sum(1); f = np.maximum(mad(Z / sg, 1), 1e-2) / np.sqrt(np.maximum(1 - h, .05))
        if it == 0: s = s * f; s = np.maximum(s / np.median(s), .6).astype('f4')
    s = s * f; s = np.maximum(s, .6 * np.median(s)); s[h > .5] = 1e3; return Z / w[:, None], sg, s, Q, w


def row(a):
    """Numerators and variances of all tracks in one row of blocks. Tracks (n, T, 3, 2): three points per bin."""
    d, y0, mode, bins, TR, xs = a; cfg = clean.CFG[mode]; meta = json.load(open(d + '/meta.json')); t0 = np.array([b['btjd'] for b in meta['bins']]); idx = np.array([b['bin'] for b in meta['bins']]); tn = np.array([b['noise'] for b in meta['bins']]); n = len(TR); out = np.zeros((n, 4))
    ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4); on = (TR[..., 1] > y0 - 6) & (TR[..., 1] < y0 + BLK + 6); need = np.where(on.any((1, 2)))[0]
    if not len(need): return out
    use = {x0: [i for i in need if ((TR[i, ..., 0] > x0 - 6) & (TR[i, ..., 0] < x0 + BLK + 6) & on[i]).any()] for x0 in xs}; cube = np.load(d + '/cube.npy', mmap_mode='r'); t = np.array([t0[g].mean() for g in bins]); nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins]); T = len(bins); H = yb - ya
    ast = clean.asteroids(meta); ns = max(1, int(cfg['hours'])); sub = ((np.arange(ns) + .5) / ns - .5) * cfg['hours'] / 24; mov = [(V, np.interp(t + q, tr[:, 0], tr[:, 1], np.nan, np.nan), np.interp(t + q, tr[:, 0], tr[:, 2], np.nan, np.nan)) for V, tr in ast for q in sub]
    for x0, I in use.items():
        if not I: continue
        C = np.array(cube[:, ya:yb, x0:x0 + BLK]).astype('f4')[idx]; X = np.stack([C[g].mean(0) for g in bins]); r, sg, s, Q, w = fit(X.reshape(T, -1), t, cfg, nz); sg = np.maximum(sg, .6 * np.percentile(sg, 20)); q = np.clip(r / (sg[None] * s[:, None]), -cfg['clip'], cfg['clip']).reshape(T, H, BLK); G = T // cfg['red']; m = q[:G * cfg['red']].reshape(G, cfg['red'], H, BLK).mean(1)
        rho = np.maximum(1, cfg['red'] * np.median(m * m, 0) / .455 / np.maximum(np.median(q * q, 0) / .455, .05) / 1.6) if mode == 'slow' else np.maximum(1, cfg['red'] * (m * m).mean(0) / np.maximum((q * q).mean(0), .05) / 1.2)
        q /= np.sqrt(rho); sd = sg.reshape(H, BLK)[None] * s[:, None, None] * np.sqrt(rho); R = q / sd; IV = 1 / sd**2; R[:, :y0 - ya] = 0; IV[:, :y0 - ya] = 0; R[:, y0 - ya + BLK:] = 0; IV[:, y0 - ya + BLK:] = 0
        for V, mx, my in mov:
            rad = 12 if V < 10 else 8 if V < 13 else 5 if V < 15 else 3.6 if V < 17 else 2.6
            for k in np.where(np.isfinite(mx) & (my > ya - rad) & (my < yb + rad) & (mx > x0 - rad) & (mx < x0 + BLK + rad))[0]: yy, xx = np.ogrid[:H, :BLK]; z = (xx + x0 - mx[k])**2 + (yy + ya - my[k])**2 <= rad * rad; R[k][z] = 0; IV[k][z] = 0
        sec, cam, ccd = meta['sector'], meta['cam'], meta['ccd']; A = prf.model(sec, cam, ccd, x0 + BLK / 2, y0 + BLK / 2); K = prf.kernel(A, 3).astype('f4'); nn = clean.corr(R, K); vv = clean.corr(IV, K * K); bad = (np.abs(nn[:, ::2, ::2]) > 4 * np.sqrt(np.maximum(vv[:, ::2, ::2], 1e-9))).mean((1, 2)); bad = bad > max(.01, 3 * np.median(bad) + .005)
        if bad.mean() > .25: bad[:] = False
        R[bad] = 0; IV[bad] = 0
        for i in I:
            P = TR[i]; c = np.rint(P[:, 1]).astype(int); a, b = max(0, c[:, 0].min() - 5 - x0), min(BLK, c[:, 0].max() + 6 - x0); e, f = max(0, c[:, 1].min() - 5 - ya), min(H, c[:, 1].max() + 6 - ya)
            if a >= b or e >= f: continue
            S = sum(prf.stamp(A, P[:, k, 0] - c[:, 0], P[:, k, 1] - c[:, 1]) for k in range(3)) / 3; x = np.zeros((T, f - e, b - a), 'f4')
            for k in range(T):
                xa, yb_ = c[k, 0] - 5 - x0 - a, c[k, 1] - 5 - ya - e; u0, u1 = max(0, xa), min(b - a, xa + 11); v0, v1 = max(0, yb_), min(f - e, yb_ + 11)
                if u0 < u1 and v0 < v1: x[k, v0:v1, u0:u1] = S[k, v0 - yb_:v1 - yb_, u0 - xa:u1 - xa]
            y = x.reshape(T, -1); g = (y - Q @ (Q.T @ (y * w[:, None])) / w[:, None]).reshape(x.shape); rr, iv = R[:, e:f, a:b], IV[:, e:f, a:b]; out[i] += (x * rr).sum(), (x * x * iv).sum(), (g * rr).sum(), (g * g * iv).sum()
    return out


def rescore(d, F, paths, nctl=40, seed=4, procs=4):
    """paths (n, T, 2) at the bin times. Returns base and fixed S/N for each, and the scatter of the displaced copies."""
    d = str(d); meta = F.meta; bins = clean.groups(meta, clean.CFG[F.mode]['hours']); lo, hi = meta.get('blocks', [0, 2048]); rng = np.random.default_rng(seed); t = F.t; v = np.gradient(paths, t, axis=1); h = clean.CFG[F.mode]['hours'] / 24; three = lambda q, u: np.stack([q - u * h / 3, q, q + u * h / 3], 2)
    TR = [three(paths, v)]; n = len(paths)
    for i in range(n):
        p = paths[i]; m = p.mean(0); o = []
        while len(o) < nctl:
            s = rng.uniform(-110, 110, 2); q = m + s
            if np.hypot(*s) > 10 and 6 < q[0] < 2041 and lo + 6 < q[1] < hi - 6: o.append(s)
        TR.append(three(p[None] + np.array(o)[:, None], np.repeat(v[i][None], nctl, 0)))
    TR = np.concatenate(TR)
    with ProcessPoolExecutor(procs) as p: O = sum(p.map(row, [(d, y, F.mode, bins, TR, range(x, x + 4 * BLK, BLK)) for y in range(lo, hi, BLK) for x in range(0, 2048, 4 * BLK)]))
    b = O[:, 0] / np.sqrt(np.maximum(O[:, 1], 1e-9)); g = O[:, 2] / np.sqrt(np.maximum(O[:, 3], 1e-9)); out = []
    ctl = lambda q, i: q[n + i * nctl:n + (i + 1) * nctl]; mad = lambda q: 1.4826 * np.median(abs(q - np.median(q)))
    for i in range(n):
        w = ctl(O[:, 1], i) > .3 * O[i, 1]; cb, cg = ctl(b, i)[w], ctl(g, i)[w]
        if len(cb) < 12: out.append(None); continue
        out.append(dict(base=round(float((b[i] - np.median(cb)) / mad(cb)), 2), fixed=round(float((g[i] - np.median(cg)) / mad(cg)), 2), raw_base=round(float(b[i]), 2), raw_fixed=round(float(g[i]), 2), controls=len(cb), unit_base=round(float(mad(cb)), 3), unit_fixed=round(float(mad(cg)), 3), sens=round(float(np.sqrt(O[i, 3]) / mad(cg)), 2), sens_copies=round(float(np.median(np.sqrt(ctl(O[:, 3], i)[w])) / mad(cg)), 2), flux=round(float((g[i] - np.median(cg)) / np.sqrt(O[i, 3])), 4), flux_err=round(float(mad(cg) / np.sqrt(O[i, 3])), 4), best_control_fixed=round(float(((cg - np.median(cg)) / mad(cg)).max()), 2)))
    return out
