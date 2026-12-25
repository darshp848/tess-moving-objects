"""Orbits through the positions of 2009 (CFHT) and 2018 (Bok) only, as a family with two numbers.
s: arcsec along the long axis of the predicted place at REF (positive = east). t: standard deviations of the second weak direction.
family.py -> a14-blind/family.json. EPH = path of de440s.bsp."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orbit import *
from scipy.interpolate import CubicSpline
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PSV = HERE + '/../assistant/report/mpc-final/TMOA14.psv'
REF = '2013-11-27T07:00:00'; SN = np.arange(-120, 121, 10.)
def read():
    P = []
    for l in open(PSV):
        q = l.rstrip('\n').split('|')
        if len(q) > 10 and q[1] == 'TMOA14' and q[4] in ('T14', '695') and q[5][:4] in ('2009', '2018'): P.append((q[4], q[5], float(q[6]), float(q[7]), float(q[8]), float(q[9])))
    return P
def state(el, ep):
    a, e = el['a'], el['e']; M = np.radians(el['M']); E = M
    for _ in range(50): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    n = np.sqrt(GMS / a**3); r = a * (1 - e * np.cos(E)); q = np.sqrt(1 - e * e); o, w, i = map(np.radians, (el['node'], el['peri'], el['i']))
    Rz = lambda t: np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]]); Rx = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
    R = Rx(np.radians(23.43929111)) @ Rz(o) @ Rx(i) @ Rz(w); p, v = K[0, 10].compute_and_differentiate(ep)
    return np.r_[R @ [a * (np.cos(E) - e), a * q * np.sin(E), 0] + p / AU, a * a * n / r * (R @ [-np.sin(E), q * np.cos(E), 0]) + v / AU]
class Family:
    """sky place for any s, t at given times; states x(s) + t * second(s=0)"""
    def __init__(f):
        j = json.load(open(HERE + '/family.json')); f.ep = j['epoch']; f.s = np.array(j['s']); f.X = np.array(j['states']); f.second = np.array(j['second']); f.chi2 = np.array(j['chi2'])
    def nodes(f, utc, stn, T=(-2, -1, 0, 1, 2)):
        jd, O = observer(utc, [stn] * len(utc)); return {t: sky(f.X + t * f.second, f.ep, jd, O) for t in T}      # (nodes, times, 3)
if __name__ == '__main__':
    P = read(); jd, O = observer([p[1] for p in P], [p[0] for p in P]); ra, de = np.array([p[2] for p in P]), np.array([p[3] for p in P]); sg = np.array([p[4:6] for p in P]); ep = 2458464.5
    # the start is only a start: the fit runs until chi-square stops falling, and 2012, 2013, 2021 are not in the data
    x, C, r, c = fit(state(dict(a=26.9, e=.447, i=24.89, node=25.64, peri=75.4, M=357.7), ep), ep, jd, O, ra, de, sg); print('positions', len(P), 'chi2 %.2f of %d' % (c, 2 * len(P) - 6))
    j0, o0 = observer([REF], ['F51']); f0, U = predict(x, C, ep, j0, o0); w, V = np.linalg.eigh(U[0]); ax = V[:, 1] * np.sign(V[0, 1]); print('REF place', f0[0], '1 sigma %.2f x %.3f' % (w[1]**.5, w[0]**.5), 'long axis (east, north)', ax)
    # constrained orbits: the place at REF lies at s along the axis (one more datum, 0.002 arcsec along, free across)
    def con(s, x):
        for _ in range(6):
            T = sky(np.vstack([x] + [x + SC * (np.arange(6) == k) for k in range(6)]), ep, np.r_[jd, j0], np.vstack([O, o0])); res = diff(ra, de, T[0, :-1, 0], T[0, :-1, 1]); J = np.array([diff(T[k, :, 0], T[k, :, 1], T[0, :, 0], T[0, :, 1]) for k in range(1, 7)])
            now = diff(T[0, -1:, 0], T[0, -1:, 1], f0[0, 0], f0[0, 1])[0] @ ax; A = np.vstack([(J[:, :-1] / sg).reshape(6, -1).T, (J[:, -1] @ ax)[None] / .002]); b = np.r_[(res / sg).ravel(), (s - now) / .002]; m = np.sqrt((A * A).sum(0)); x = x + np.linalg.lstsq(A / m, b, rcond=None)[0] / m * SC
        T = sky(x, ep, jd, O); return x, float(((diff(ra, de, T[0, :, 0], T[0, :, 1]) / sg)**2).sum()), A, m
    XS = {0.: con(0., x)}
    for sgn in (1, -1):
        y = XS[0.][0]
        for s in SN[SN > 0] * sgn: XS[s] = con(s, y); y = XS[s][0]
    A, m = XS[0.][2:]; u_, sv, vt = np.linalg.svd(A / m); print('singular values', sv)
    # weak directions left when s is fixed, ranked by their effect on the sky in 2010 to 2015
    Cc = np.linalg.pinv((A / m).T @ (A / m), rcond=1e-15) / np.outer(m, m); D = ['2010-11-10T10:00:00', '2011-11-16T07:00:00', '2012-10-24T13:00:00', '2013-01-15T07:00:00', '2013-11-27T07:00:00', '2014-10-08T12:00:00', '2014-12-02T09:00:00', '2018-11-01T10:00:00', '2020-01-10T07:00:00', '2021-01-15T07:00:00', '2022-01-15T07:00:00', '2024-01-15T07:00:00']
    j, o = observer(D, ['F51'] * len(D)); x = XS[0.][0]; T = sky(np.vstack([x] + [x + SC * (np.arange(6) == k) for k in range(6)]), ep, j, o); J = np.array([diff(T[k, :, 0], T[k, :, 1], T[0, :, 0], T[0, :, 1]) for k in range(1, 7)])
    B = J[:, :7].reshape(6, -1).T; W, Q = np.linalg.eigh(B @ Cc @ B.T); print('shares of the rest on the sky, 2010 to 2014:', np.round(W[::-1][:5] / W.sum(), 4)); q = Q[:, -1]; d = Cc @ B.T @ q / np.sqrt(W[-1])     # second weak direction, 1 sigma, in units of SC
    for k, n in enumerate(D): cv = J[:, k].T @ Cc @ J[:, k]; z = J[:, k].T @ d; left = cv - np.outer(z, z); print(n[:10], 's fixed: rest %.2f x %.2f; second direction (E, N) %+.2f %+.2f; what is left %.3f' % (*np.sqrt(np.linalg.eigvalsh(cv)[::-1].clip(0)), *z, np.sqrt(max(np.linalg.eigvalsh(left)[1], 0))))
    for s in SN: print('s %+.0f chi2 %.2f a %.3f' % (s, XS[s][1], elements(XS[s][0], ep)['a']), end='; ')
    json.dump(dict(epoch=ep, ref=REF, ref_place=f0[0].tolist(), axis=ax.tolist(), sigma=[w[1]**.5, w[0]**.5], s=SN.tolist(), states=[XS[s][0].tolist() for s in SN], chi2=[XS[s][1] for s in SN], second=(d * SC).tolist()), open(HERE + '/family.json', 'w'), indent=1)
