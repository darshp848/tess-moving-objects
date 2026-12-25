"""Place of the accepted link in the family (s, t): orbit through the positions of 2009, 2018 and the five accepted Pan-STARRS positions of 2012 and 2013. Used only to say where the peak should be."""
from family import *; import family
P = family.read()
for l in open(HERE + '/TMOA14-report-2.psv'):
    q = l.rstrip('\n').split('|')
    if len(q) > 10 and q[1] == 'TMOA14' and q[4] == 'F51': P.append((q[4], q[5], float(q[6]), float(q[7]), float(q[8]), float(q[9]))); print(q[2], q[5], q[11:14])
F = Family(); jd, O = observer([p[1] for p in P], [p[0] for p in P]); sg = np.array([p[4:6] for p in P]); ra, de = np.array([p[2] for p in P]), np.array([p[3] for p in P]); k = list(F.s).index(-20.)
x, C, r, c = fit(F.X[k], F.ep, jd, O, ra, de, sg); print(len(P), 'positions, chi2 %.1f of %d' % (c, 2 * len(P) - 6))
D = ['2010-11-10T10:00:00', '2011-11-16T07:00:00', '2012-10-24T13:00:00', '2013-11-27T07:00:00', '2014-10-08T12:00:00', '2014-12-02T09:00:00']; j, o = observer(D, ['F51'] * 6); Y = sky(x, F.ep, j, o)[0]; s = np.arange(-60, 20, .05); t = np.arange(-2, 2.01, .1); N = {q: sky(F.X + q * F.second, F.ep, j, o) for q in t}; best = None
for q in t:
    R = CubicSpline(F.s, N[q][:, :, 0])(s), CubicSpline(F.s, N[q][:, :, 1])(s); d = np.hypot((R[0] - Y[:, 0]) * np.cos(np.radians(Y[:, 1])), R[1] - Y[:, 1]) * 3600; m = d.max(1); i = m.argmin()
    if best is None or m[i] < best[0]: best = (float(m[i]), float(s[i]), float(q))
print('accepted link: s %.2f, t %.1f, largest misfit %.3f arcsec' % (best[1], best[2], best[0])); json.dump(dict(s=best[1], t=best[2], misfit=best[0]), open(HERE + '/accepted.json', 'w'))
