import sys; sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import numpy as np, third
from lite import link, ephem
from search.orbit import elements
T = dict(D=[('s0002_1_1', 'slow', 430, 932), ('s0029_1_1', 'slow', 539, 989), ('s0069_1_1', 'slow', 1719.6, 1410.6)], TNO11=[('s0001_1_2', 'slow', 1612, 1786), ('s0028_1_2', 'slow', 2039, 1543), ('s0069_1_1', 'slow', 1929.7, 1678.6)])
for n, L in T.items():
    t = [third.track(*x) for x in L]; q, D, P = third.cloud(t, n=200); X = []; V = []; k = int(round(D.t0 - link.PT[0])); sun, sv = link.PP[k, 0], (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2
    for p in P: g = p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X.append(D.o0 + u / g - sun); V.append((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / g - sv)
    E = elements(np.array(X), np.array(V)); print(n, 'chi2', round(q['chi2'], 2), 'dof', q['dof'], 'JD', D.t0, {a: (round(float(np.median(v)), 2), round(float(np.std(v)), 2)) for a, v in E.items()})
    for x in t:
        jd = (x['line']['start'] + x['line']['stop']) / 2; o = ephem.tess(np.array([jd])); 
        i = int(round(jd - link.PT[0])); s = link.PP[i, 0]; ps, vs = link.propagate(np.array(X[0]) + sun, np.array(V[0]) + sv, D.t0, np.array([jd]), link.PT[0], link.PP, link.MASS)[0].reshape(2, 3)
        print('   ', x['id'], 'z', x['z'], 'V', round(x['V'], 2), 'own delta', round(x['delta'], 1), 'orbit: delta %.2f r %.2f' % (np.linalg.norm(ps - o[0]), np.linalg.norm(ps - s)))
