"""Which ZTF nights could show an object alone: expected S/N per night from the IRSA list (no pixels). python ztfnights.py ORBIT.json MR MG MI LIST.json [LIST.json ...] OUT.json"""
import sys, json, numpy as np, eph, collections
from matplotlib.path import Path
o = json.load(open(sys.argv[1])); M = dict(zip(('zr', 'zg', 'zi'), map(float, sys.argv[2:5]))); I = {}
for f in sys.argv[5:-1]:
    for v in json.load(open(f)).values():
        for x in v: I[x[0]] = x
I = sorted(I.values(), key=lambda x: x[1]); jd = np.array([x[1] + .5 / 86400 + x[2] / 172800 for x in I]); F = eph.integrate(np.array(o['state']), o['epoch'], jd.min() - 5, jd.max() + 5); r, d = (np.ravel(v) for v in eph.sky(F, jd, 'I41')); N = collections.defaultdict(list); n = 0
for x, j, a, b in zip(I, jd, r, d):
    c = np.cos(np.radians(b)); q = np.array(x[6]).reshape(4, 2); P = np.c_[(q[:, 0] - a) * c, q[:, 1] - b] * 3600
    if not Path(P).contains_point((0, 0)): continue
    e = np.roll(P, -1, 0) - P; edge = np.min(abs(P[:, 0] * e[:, 1] - P[:, 1] * e[:, 0]) / np.hypot(*e.T)); fl = x[0].split('_')[3]; n += 1
    if edge < 40 or x[5] >= 2 ** 25 or x[4] < 19: continue
    N[int(np.floor(j - .1))].append(dict(name=x[0], jd=float(j), filt=fl, sn=float(5 * 10 ** (.4 * (x[4] - M[fl]))), maglim=x[4], seeing=x[3], ra=float(a), dec=float(b)))
T = sorted(([k, float(np.sqrt(sum(y['sn'] ** 2 for y in v))), v] for k, v in N.items()), key=lambda t: -t[1]); s = np.array([t[1] for t in T]); print('images that hold the place', n, 'usable', sum(map(len, N.values())), 'nights', len(T), 'expected S/N >=5:', (s >= 5).sum(), '>=3:', (s >= 3).sum(), '>=2.5:', (s >= 2.5).sum(), '>=2:', (s >= 2).sum())
for t in T[:12]: print(t[0], round(t[1], 2), collections.Counter(y['filt'] for y in t[2]))
from math import erf; pas = lambda z: .5 * (1 - erf((5 - z) / 2 ** .5)); print('nights expected to pass S/N 5: %.1f' % sum(map(pas, s))); json.dump(T, open(sys.argv[-1], 'w'))
