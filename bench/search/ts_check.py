"""Check of the set-up: bright sources (V 17 and 18.5) on straight lines inside the program's own speed grid, in cut-outs without fakes.
If the format, the signs and the scale are right, it must find them. usage: ts_check.py; then bun ts_run.ts check"""
import sys, json, numpy as np
sys.argv = ['x', 's0010_1_4', '7']; src = open('/opt/b/search/ts_make.py').read().split("for f in F:")[0]; exec(src)
from search import prf
A = prf.model(10, 1, 4, 768, 1408); tref = (t[0] + t[-1]) / 2; T = []
class Wrap:       # adds the source to the 1 h bins of the cut-out
    def __init__(s, cx, cy, vx, vy, fl): s.a = (cx, cy, vx, vy, fl)
    def __getitem__(s, k):
        cx, cy, vx, vy, fl = s.a; X = np.array(B[k], 'f4'); px, py = vx * (t - tref), vy * (t - tref); q = np.where((abs(px) < 14) & (abs(py) < 14))[0]; c = np.rint(np.c_[px, py]).astype(int); K = prf.stamp(A, px[q] - c[q, 0], py[q] - c[q, 1]); P = np.zeros((len(t), S + 30, S + 30), 'f4')
        for j, i in enumerate(q): P[i, 24 + c[i, 1] - 5:24 + c[i, 1] + 6, 24 + c[i, 0] - 5:24 + c[i, 0] + 6] += fl * K[j]
        return X + P[:, 15:15 + S, 15:15 + S]
n0 = n; n = 'check'; r = np.random.default_rng(7)
for k in range(40):
    x, y = R['x0'] + int(r.integers(30, 990)), R['y0'] + int(r.integers(30, 990)); V = 17. if k < 20 else 18.5; a, d = w.all_pix2world([[x, y], [x + 1, y], [x, y + 1]], 0).T; cd = np.cos(np.deg2rad(d[0])); J = np.array([[(a[1] - a[0]) * cd, (a[2] - a[0]) * cd], [d[1] - d[0], d[2] - d[0]]]) * 150
    v = np.linalg.solve(J, [r.uniform(-2.5, -.9), r.uniform(-.9, .4)]); cut(Wrap(x, y, *v, 10 ** (-.4 * (V - .65 - 20.44))), x, y, f'c{k:02d}'); T.append(dict(V=V, vx=v[0], vy=v[1]))
for o, q in zip(out, T): o.update(q)
json.dump(out, open('/opt/b/search/ts/check_list.json', 'w'), default=float)
