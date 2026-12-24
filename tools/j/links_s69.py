"""S69 1-1 slow peaks (1719.6, 1410.6) and (1929.7, 1678.6) against the open peaks whose boxes lie there: pairs, then triples."""
import sys; sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import numpy as np, itertools, third, lite
from lite import link
f = lambda q: 'no fit' if q is None else link.verdict(q) + ' ' + ' '.join(f'{k} {float(q[k]):.3g}' for k in ('chi2', 'prob', 'r', 'rho', 'a', 'e', 'i', 'q'))
P = [('s0002_1_1', 'slow', 430, 932), ('s0002_1_1', 'slow', 583, 792), ('s0029_1_1', 'slow', 984, 528), ('s0029_1_1', 'slow', 1954, 1554), ('s0029_1_1', 'slow', 539, 989), ('s0029_1_1', 'slow', 1028, 1056), ('s0001_1_2', 'slow', 1612, 1786), ('s0028_1_2', 'slow', 2039, 1543)]
A = {k: third.track('s0069_1_1', 'slow', *k) for k in ((1719.6, 1410.6), (1929.7, 1678.6))}; T = {p: third.track(*p) for p in P}; L = {}
for k, a in A.items():
    for p, t in T.items():
        q = link.fit([t, a]); v = link.verdict(q) == 'LINK'
        if v: L.setdefault(k, []).append(p); print(k, 'with', p, 'z', t['z'], 'own distances', round(t['delta'], 1), round(a['delta'], 1), 'V', round(t['V'], 2), round(a['V'], 2), f(q), flush=True)
    for x, y in itertools.combinations(L.get(k, []), 2):
        if x[0] != y[0]: print('  THREE', x, y, f(link.fit([T[x], T[y], a])), flush=True)
