"""Star-subtraction variants, measured as S/N of injections on their true track, in four strips of 128 rows.

python -m methods.clean2 make DIR            cube_t.npy with 1500 injections of V 21.0 (seed 21), put in before subtraction
python -m methods.clean2 test DIR name=knot:2,npc:48 ...
Options: knot (days), npc, shrink (1: empirical-Bayes shrinkage of the spline part), pcshrink, wide (1: neighbours blocks give the components)
"""
import search, json, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import clean, geom, inject, stack
from search.clib import direct, crms
import os
MODE = os.environ.get('MODE', 'fast'); EDGE = dict(fast=[6, 8, 10, 14, 18.1], slow=[1, 2, 3, 4.5, 6.1])[MODE]; SFX = '' if MODE == 'fast' else '_slow'
ROWS = (256, 1024, 1664)


def block(X, t, cfg, tn):
    """As clean.block, with the options above. Default options give the same numbers as clean.block."""
    T, P = X.shape; s = (np.maximum(tn, 1e-3) / np.median(tn)).astype('f4'); X = X - np.median(X[::3], 0); mad = crms; sh, psh = cfg.get('shrink', 0), cfg.get('pcshrink', 0)
    def fit(Q, ns, Y, sg):
        c = Q.T @ Y
        if cfg.get('wien'):
            e = (c / sg) ** 2; k0 = 1; n = int(cfg['wien']); p = e[k0:].mean(0); o = np.argsort(p); g = np.ones_like(c)
            for a in np.array_split(o, n): g[k0:, a] = np.clip(1 - cfg.get('wk', 1.) / np.maximum(np.minimum(e[k0:, a], 400).mean(1), 1e-6), 0, 1)[:, None]
            return Q @ (c * g), g
        if sh or psh:
            g = np.ones_like(c); e = (c / sg) ** 2
            if sh:   # constant and slope kept; prior variance of the other spline modes per pixel, smoothed over 6 neighbouring modes
                m = e[2:ns]; k = np.ones(7) / 7; q = np.apply_along_axis(lambda a: np.convolve(np.pad(a, 3, 'reflect'), k, 'valid'), 0, m) if ns - 2 > 14 else np.broadcast_to(m.mean(0), m.shape)
                g[2:ns] = np.maximum(0, 1 - sh / np.maximum(q, 1e-6))
            if psh: m = e[ns:]; k = m.reshape(m.shape[0], -1).mean(1); g[ns:] = np.maximum(0, 1 - psh / np.maximum(e[ns:].mean(0), 1e-6))
            c = c * g
        return Q @ c, (g if (sh or psh) else None)
    for it in range(2):
        w = 1 / s
        if sh:      # splines ordered from slow to fast: orthogonal cosines have the same span at the knot scale
            n = max(1, int(round((t[-1] - t[0]) / cfg['knot']))) + 3; u = (t - t[0]) / (t[-1] - t[0]); S = np.cos(np.pi * u[:, None] * np.arange(n)).astype('f4') * w[:, None]
        else: S = clean.splines(t, cfg['knot']).astype('f4') * w[:, None]
        if cfg.get('wien'): S = np.c_[w[:, None], S[:, 1:]].astype('f4')     # constant first, kept whole
        Q = np.linalg.qr(S)[0].astype('f4'); ns = Q.shape[1]; Y = X * w[:, None]; Z = Y - Q @ (Q.T @ Y); sg = np.maximum(mad(Z, 0), 1e-3); Z = np.clip(Z / sg, -4, 4)
        if cfg['npc']: C = Z @ Z.T; ev, U = np.linalg.eigh(C); U = U[:, -cfg['npc']:]; Q = np.linalg.qr(np.c_[Q, U])[0].astype('f4')
        Z = Y - Q @ (Q.T @ Y); sg = np.maximum(mad(Z, 0), 1e-3); lim = 3.5 * sg; Z2 = np.clip(Z, -lim, lim); Y2 = Y - Z + Z2
        m, g = fit(Q, ns, Y2, sg); Z = Y - m; sg = np.maximum(mad(Z, 0), 1e-3)
        h = (Q * Q).sum(1) if g is None else (Q * Q) @ g.mean(1); f = np.maximum(mad(Z / sg, 1), 1e-2) / np.sqrt(np.maximum(1 - h, .05))
        if it == 0: s = s * f; s = np.maximum(s / np.median(s), .6).astype('f4')
    s = s * f; s = np.maximum(s, .6 * np.median(s)); s[h > .5] = 1e3
    return Z / w[:, None], sg, s


def job(a):
    d, y, c, tag, bins = a; clean.CFG[MODE].update({k: v for k, v in c.items()})
    if c.get('mine') or c.get('shrink') or c.get('pcshrink') or c.get('wien'): clean.block = block
    if c.get('blk'):
        clean.BLK = int(c['blk'])
        for q in ([y, y + 64] if clean.BLK == 64 else [y // 256 * 256]): clean.work((d, q, MODE, tag, bins, f'cube_t{SFX}.npy'))
        return
    clean.work((d, y, MODE, tag, bins, f'cube_t{SFX}.npy'))


def make(d):
    d = Path(d); L = inject.run(d, MODE, 1500, seed=21, mags=(21., 21.001), dst=f'cube_t{SFX}.npy'); json.dump(L, open(d / f'inj_t{SFX}.json', 'w'))


def test(d, confs, seed=3, rows=ROWS):
    d = Path(d); meta = json.load(open(d / 'meta.json')); bins = clean.groups(meta, clean.CFG[MODE]['hours']); b = meta['bins']; inj = json.load(open(d / f'inj_t{SFX}.json')); tr = (b[0]['btjd'] + b[-1]['btjd']) / 2
    json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins], open(d / f't_{MODE}.json', 'w')); keep = {}
    for name, c in confs:
        t0 = time.time(); tag = '_t'
        for q in 'ND': np.lib.format.open_memmap(d / f'{q}_{MODE}{tag}.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
        np.lib.format.open_memmap(d / f'norm_{MODE}{tag}.npy', mode='w+', dtype='f4', shape=(32, 32))
        with ProcessPoolExecutor(int(os.environ.get("NP", 3))) as p: list(p.map(job, [(str(d), y, c, tag, bins) for y in rows]))
        tc = time.time() - t0; F = stack.Field(d, MODE, tag); r = np.random.default_rng(seed); out = []; n0 = []
        for o in inj:
            T = None
            for y0 in rows:
                if abs(o['y'] - y0 - 64) > 400: continue
                if T is None: T = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr); q = T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
                i = (q[:, 1] > y0 + 1) & (q[:, 1] < y0 + 126) & (q[:, 0] > 1) & (q[:, 0] < 2045)
                if i.mean() < .4: continue
                Q = q[None] + np.c_[np.r_[0, r.uniform(-300, 300, 40)], np.r_[0, r.uniform(y0 + 2, y0 + 125, 40) - q[i, 1].mean()]][:, None]; Q[:, ~i] = -99
                a, w = direct(F.N, F.D, Q[..., 0], Q[..., 1], F.g, 8, clean.UN, clean.UD); z = a.sum(1) / np.sqrt(np.maximum(w.sum(1), 1)); out.append((o['rate'], z[0] / np.sqrt(i.mean()), w[0].sum() > 20 * i.sum() / 400)); n0 += [(o['rate'], q) for q in z[1:][w[1:].sum(1) > .07 * len(F.t)]]
        n0 = np.array(n0); A = np.array(out); e = EDGE; U = []
        for p, q in zip(e, e[1:]):       # noise unit per speed class
            h = (n0[:, 0] >= p) & (n0[:, 0] < q); m = np.median(n0[h, 1]); sd = 1.4826 * np.median(abs(n0[h, 1] - m)); n0[h, 1] = (n0[h, 1] - m) / sd; U.append(sd); h = (A[:, 0] >= p) & (A[:, 0] < q); A[h, 1] = (A[h, 1] - m) / sd
        n0 = n0[:, 1]; k = A[:, 2] > 0; keep[name] = A
        B = keep[confs[0][0]]; g = k & (B[:, 2] > 0); dr = lambda m: np.median(A[m, 1]) / np.median(B[m, 1])
        rt = [g & (A[:, 0] >= p) & (A[:, 0] < q) for p, q in zip(e, e[1:])]; bs = np.random.default_rng(1); er = [np.std([dr(bs.choice(np.where(m)[0], m.sum())) for _ in range(200)]) for m in [g] + rt]
        print(f'{name:16s} n {g.sum()} median S/N {np.median(A[k,1]):.2f} by rate {" ".join(f"{np.median(A[m,1]):.2f}" for m in rt)} | against first: all {dr(g):.3f}+-{er[0]:.3f} by rate {" ".join(f"{dr(m):.3f}+-{u:.3f}" for m, u in zip(rt, er[1:]))} | noise {' '.join(f'{u:.2f}' for u in U)} beyond 4: {(n0>4).mean()*1e4:.1f}e-4 -4: {(n0<-4).mean()*1e4:.1f}e-4 3: {(abs(n0)>3).mean()*1e3:.1f}e-3 | {tc:.0f}s', flush=True)
    return keep


if __name__ == '__main__':
    if sys.argv[1] == 'make': make(sys.argv[2])
    else:
        C = []
        for a in sys.argv[3:]:
            n, _, r = a.partition('='); C.append((n, {k: (int(v) if k == 'npc' else float(v)) for k, v in (z.split(':') for z in r.split(',') if z)}))
        test(sys.argv[2], C)
