"""After the pass: where is it, is it steady, does it cost the orbit fit anything, asteroids on the path, time reversed, other speeds. Diagnostics, run after the look."""
import sys; sys.argv = ['third_test.py', 'test', 'may']; sys.path.insert(0, 'results/followup/code/s11')
import json, numpy as np, third_test as T
from pathlib import Path
from search import stack, known, clean
from search.clib import direct
X, O = T.bundle(); J = T.J; C0 = np.array(J['cov']); x0 = np.array(J['state']); sc = np.sqrt(np.diag(C0)); L = np.linalg.inv(np.linalg.cholesky(C0 / np.outer(sc, sc))); maha = (((X - x0) / sc) @ L.T)**2; maha = maha.sum(1)
F, Q = {}, {}
for s, (c, k) in T.SEC.items(): F[s] = stack.Field(Path(f'data/s{s:04}_{c}_{k}'), 'fast'); Q[s] = T.paths(O, s, F[s].meta, F[s].t)(F[s].t)
def ab(s, q, G=1):
    n = len(F[s].t); g = np.minimum(np.arange(n) * G // n, G - 1).astype('i4'); return direct(F[s].N, F[s].D, q[..., 0], q[..., 1], g, G, clean.UN, clean.UD)
A = {s: [v[:, 0] for v in ab(s, Q[s])] for s in T.SEC}; z = (A[100][0] + A[101][0]) / np.sqrt(A[100][1] + A[101][1]) / .86
print('best z', z.max().round(2)); post = z * np.abs(z) / 2 - maha / 2; i = post.argmax(); j = z.argmax(); print('best by z: z', z[j].round(2), 'chi2 cost in the orbit fit', maha[j].round(1), '| best by z^2 - cost: z', z[i].round(2), 'cost', maha[i].round(1)); print('z against cost', [(c, round(float(z[maha < c].max()), 2)) for c in (2, 4, 6, 9, 12, 16, 25)])
for name, q in (('max z', j), ('best compromise', i)):
    for s in T.SEC:
        a, b = ab(s, Q[s][q][None], 6); m = len(F[s].t) // 2; print(name, 'S', s, 'mid time', round(F[s].t[m], 2), 'x y', Q[s][q, m].round(2), 'shift', (Q[s][q, m] - Q[s][0, m]).round(2), 'six parts z', (a[0] / np.sqrt(np.maximum(b[0], 1e-3)) / .86).round(1), 'flux', (a[0] / np.maximum(b[0], 1e-3)).round(2), 'sum z', round(float(a.sum() / np.sqrt(b.sum()) / .86), 2))
# map of shifts around the best track, no orbit constraint
for s in T.SEC:
    g = np.arange(-8, 8.01, .5); B = Q[s][j][None] + np.stack(np.meshgrid(g, g), -1).reshape(-1, 1, 2); a, b = ab(s, B); M = (a[:, 0] / np.sqrt(np.maximum(b[:, 0], 1e-3)) / .86); o = np.argsort(-M)[:1]; near = np.hypot(*(B[:, 0] - Q[s][j][0]).T) < 1.6
    print('S', s, 'shift map: highest', M.max().round(2), 'at', (B[o[0], 0] - Q[s][j][0]).round(1), 'highest beyond 2.5 px', M[np.hypot(*(B[:, 0] - Q[s][j][0]).T) > 2.5].max().round(2))
    r = Q[s][j][::-1][None] + 0; a, b = ab(s, r + np.stack(np.meshgrid(np.arange(-3, 3.1, .75), np.arange(-3, 3.1, .75)), -1).reshape(-1, 1, 2)); print('  time reversed, highest within 3 px', (a[:, 0] / np.sqrt(np.maximum(b[:, 0], 1e-3)) / .86).max().round(2))
    K = known.load_known(s, *T.SEC[s]); t = F[s].t; near = []
    for o_ in K:
        tr = np.array(o_.get('track', []), float)
        if len(tr) < 2: continue
        d = np.hypot(np.interp(t, tr[:, 0], tr[:, 1], left=np.nan, right=np.nan) - Q[s][j][:, 0], np.interp(t, tr[:, 0], tr[:, 2], left=np.nan, right=np.nan) - Q[s][j][:, 1])
        if np.nanmin(np.r_[d, 99]) < 3: near.append((o_['name'], o_['V'], round(float(o_['rate_px_day']), 1), int((d < 3).sum())))
    print('  catalogued bodies within 3 px (name, V, px/day, hours):', sorted(near, key=lambda q: q[1])[:12], len(near))
