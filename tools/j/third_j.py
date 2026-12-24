"""session P's third.py for a few sectors only: python third_j.py SECTORS F1 M1 X1 Y1 F2 M2 X2 Y2"""
import sys; sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import numpy as np, third
from lite import link, known
S = set(map(int, sys.argv[1].split(','))); M = known.mids(); known.mids = lambda: {s: M[s] for s in M if s in S}
a = sys.argv[2:]; T = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in range(0, len(a), 4)]
c = third.cloud(T); q = link.fit(T); print({k: round(q[k], 3) for k in ('chi2', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')})
D, P = c[1], c[2]
for r in third.rows(D, P): print(f"S{r['sector']} {r['cam']}-{r['ccd']}", 'share', round(float(r['share']), 2), 'x', round(float(r['x']), 1), np.round(r['xr'], 1).tolist(), 'y', round(float(r['y']), 1), np.round(r['yr'], 1).tolist(), flush=True)
