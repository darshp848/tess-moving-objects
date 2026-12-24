"""Why is 2003 UP292 not in the S19 1-4 list?  python refloor/up292.py DIR"""
import sys, json, numpy as np
sys.path[:0] = ['.']
import refloor
from pathlib import Path
from scipy.interpolate import CubicSpline
from search import stack, geom, cuts, report
from search.clib import L
from search.known import load_known
d = Path(sys.argv[1]); L.omp_set_num_threads(1); F = stack.Field(d, 'slow'); o = [k for k in load_known(19, 1, 4) if 'UP292' in k['name']][0]; tr = np.array(o['track'], float); Q = np.c_[CubicSpline(tr[:, 0], tr[:, 1])(F.t), CubicSpline(tr[:, 0], tr[:, 2])(F.t)]
P = json.load(open(d / 'peaks_slow_fwd.json'))['0_768']; v = geom.linear(F.t, Q, F.tref); sd = np.interp(np.hypot(*v), np.linspace(*F.cfg['rate'], 5), P['sd']); z = lambda q: (stack.score(F, q[None, :, 0], q[None, :, 1])[2][0] - P['mean']) / sd
print('JPL path: place at mid-sector', Q[len(Q) // 2].round(1), 'speed', v.round(2), 'z', round(float(z(Q)), 2), 'x runs from', Q[0, 0].round(1), 'to', Q[-1, 0].round(1))
T = F.tile(0, 768); par, _ = geom.tracks(T, F.cfg); X, Y = T.paths(par[:, 0], par[:, 1], par[:, 2]); best = []
for j in np.where(np.hypot(par[:, 3] - v[0], par[:, 4] - v[1]) < .3)[0]:
    r = np.stack([X[j], Y[j]], 1); s = (Q - r).mean(0); s = np.rint(s)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): best.append((float(z(np.rint(r + s + [a, b]))), j, *(s + [a, b])))
best.sort(reverse=True); print('best grid tracks near it (z, track, x, y):', [(round(q[0], 2), q[1], q[2] + r.mean() * 0, q[3]) for q in best[:4]]); b = best[0]
(x, y, dl, va, vb), s, (a, w) = stack.refine(F, T, par[b[1]], 1, (b[2], b[3]), F.cfg['dv']); print('refined from there: z', round(float((s - P['mean']) / sd), 2), 'at', round(x, 1), round(y, 1), 'distance', round(dl, 1), 'bound and in range', va * va + vb * vb < 2 * geom.GM / np.linalg.norm(T.R0 + dl * T.n)); X2, Y2 = T.paths(*[np.array([q]) for q in (dl, va, vb)]); h = dict(z=float((s - P['mean']) / sd), seg=[float(p / np.sqrt(max(q, 1e-3)) / sd) for p, q in zip(a, w)], segd=[float(q) for q in w]); print('segments', np.round(h['seg'], 1), 'weights', np.round(h['segd'], 1), 'passes the cuts', cuts.good(h, mode='slow'), cuts.stats(h))
near = sorted([(round(h['z'], 2), round(h['z0'], 2), round(h['x'], 1), round(h['y'], 1), round(h['vx'], 2), bool(cuts.good(h, mode='slow'))) for h in P['hits'] if np.hypot(h['x'] - Q[len(Q) // 2, 0], h['y'] - Q[len(Q) // 2, 1]) < 40], reverse=True); print('hits within 40 px (z, grid z, x, y, vx, passes):', near[:8], 'grid peaks in the tile', P['npeak'], 'dropped as unbound or out of range', P['nout'])
