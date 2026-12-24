"""TESS places minus the ground orbits, per track: mean E, N (arcsec) and drift over the sector."""
import json, numpy as np, core
T = json.load(open('../data/tracks.json')); G = json.load(open('../data/ground_orbits.json')); L = []
for g in ('A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A10', 'A11', 'A13'):
    for k in T['groups'][g]:
        q = T['tracks'][k]; t = np.array(q['t']); X = np.array(G[g]['state']); e0 = G[g]['epoch']; t1 = float(np.round(e0 - core.TG) + core.TG); X = np.r_[X[:3] + (t1 - e0) * X[3:], X[3:]]; D = core.look(X, t1, t, core.tess(t), core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; S = core.Set(t, core.tess(t), core.unit(np.array(q['ra']), np.array(q['dec'])), np.ones(9)); e = np.stack([((S.u - D) * S.E).sum(1), ((S.u - D) * S.N).sum(1)], 1) * core.AS; m = e.mean(0); L.append(m); print(g, k, 'z %.1f' % q['z'], 'mean E %+.1f N %+.1f' % tuple(m), 'end minus start E %+.1f N %+.1f' % tuple(e[-1] - e[0]), 'largest %.1f' % np.hypot(*e.T).max())
L = np.array(L); print('median of', len(L), 'tracks', np.median(L, 0).round(1), 'spread', L.std(0).round(1))
