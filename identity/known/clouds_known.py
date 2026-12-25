"""Clouds of the known-answer groups only, from the TESS lines stored in data/tracks.json (the peak lists need not be read again).
The two cloud recipes are those of tracks.py (branch identity-2) with link.py and ephem.py (branch linker). LINK_CACHE must hold tess_geo.npy and de440s.bsp.
clouds_known.py GROUP... -> ../data/clouds.npz"""
import sys, json, numpy as np, link
T = json.load(open('../data/tracks.json')); C = {}
def state(D, P):
    u = P[:, :1] * D.F[0] + P[:, 1:2] * D.F[1] + D.F[2]; r = 1 / P[:, 4:5]; return np.c_[D.o0 + r * u, r * (P[:, 2:3] * D.F[0] + P[:, 3:4] * D.F[1]) + r * P[:, 5:6] * u]
def pair(ts, n=1500, seed=2):                                # third.cloud: fit of two sectors and its covariance
    q = link.fit(ts); D = link.Data(sorted(ts, key=lambda t: t['line']['start'])); p, c, cov = link.lm(D, np.array(q['par'])); cov = (cov + cov.T) / 2; s = np.sqrt(np.diag(cov)); w, v = np.linalg.eigh(cov / np.outer(s, s)); z = np.random.default_rng(seed).normal(size=(n, 6)) * np.sqrt(np.maximum(w, 0)) @ v.T * s; return q, D, np.vstack([p, p + z])
for g in sys.argv[1:]:
    tr = [T['tracks'][s] for s in T['groups'][g]]; tl = [dict(id=str(i), sector=i, line=t['line']) for i, t in enumerate(tr)]
    if len(tl) == 2: q, D, P = pair(tl); info = {x: round(float(q[x]), 3) for x in ('chi2', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}
    else:                                                    # one sector: all bound orbits of the line, distance free by a factor 2 either way
        D = link.Data(tl); M = np.stack([np.ones(9), D.t - D.t0], 1); P = []; rng = np.random.default_rng(1); dl = tr[0]['delta']
        while len(P) < 3000:
            k = 1 / (dl * np.exp(rng.uniform(-.7, .7))); p = np.array([0, 0, 0, 0, k, rng.uniform(-1, 1) * np.sqrt(2 * link.GM * k) * k])
            for _ in range(3): c = np.linalg.lstsq(M, D.Y - D.pred(p), rcond=None)[0]; p[:2] += c[0]; p[2:4] += c[1]
            p[:2] += rng.normal(size=2) * tl[0]['line']['sigma_pos'] / link.AS; p[2:4] += rng.normal(size=2) * tl[0]['line']['sigma_rate'] / link.AS
            if link.elements(D, p)['e'] < 1: P.append(p)
        P = np.array(P); info = {}
    C[g] = state(D, P); C[g + '_t0'] = D.t0; print(g, T['groups'][g], C[g].shape, info, flush=True)
np.savez_compressed('../data/clouds.npz', **C)
