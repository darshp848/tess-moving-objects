"""heliocentric direction of the S5 + S32 orbit in December 2003 against 2003 WN193 (42 days, MPCORB)"""
import sys, json, glob, numpy as np; sys.path[:0] = ['/home/user/revp/tools/p']
import third, lite
from lite import link; from search import orbit
def T(f, m, x, y):
    J = json.load(open([q for q in glob.glob(f'/home/user/tess-moving-objects/results/part-*/{f}' + ('_slow' if m == 'slow' else '') + '.json')][0])); L = lite.Lite(J, m); h = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); t = L.track(h); t.update(h=h, delta=h['delta'], key=(f, m), V=None, known=None); return t
q, D, P = third.cloud([T('s0005_1_1', 'slow', 697.3, 1203.0), T('s0032_1_1', 'slow', 696.3, 1275.2)]); k = int(round(D.t0 - link.PT[0])); X = []; V = []
for p in P: u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X.append(D.o0 + u / p[4] - link.PP[k, 0]); V.append((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2)
E = orbit.elements(np.array(X), np.array(V)); GM = 0.01720209895 ** 2
def helio(a, e, i, O, w, M):
    i, O, w = map(np.radians, (i, O, w)); M = (M + np.pi) % (2 * np.pi) - np.pi; F = M + 0
    for _ in range(60): F = F - (F - e * np.sin(F) - M) / (1 - e * np.cos(F))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(F / 2), np.sqrt(1 - e) * np.cos(F / 2)); r = a * (1 - e * np.cos(F)); u = w + nu
    x = np.array([np.cos(O) * np.cos(u) - np.sin(O) * np.sin(u) * np.cos(i), np.sin(O) * np.cos(u) + np.cos(O) * np.sin(u) * np.cos(i), np.sin(u) * np.sin(i)]); return np.degrees(np.arctan2(x[1], x[0])) % 360, np.degrees(np.arcsin(x[2])), r
t1 = 2453000.5; a, e = E['a'], E['e']; X = np.array(X); V = np.array(V); r = np.linalg.norm(X, axis=1); rv = (X * V).sum(1); ok = (e < 1) & (a > 0)
F0 = np.arctan2(rv / np.sqrt(GM * np.abs(a)), 1 - r / a); M0 = F0 - e * np.sin(F0); M1 = M0 + np.sqrt(GM / np.abs(a) ** 3) * (t1 - D.t0)
o = np.array([helio(a[j], e[j], E['i'][j], E['node'][j], E['peri'][j], M1[j]) for j in np.where(ok)[0]]); pc = lambda z: np.round(np.percentile(z, [2.5, 50, 97.5]), 2).tolist()
print('ours, 27 Dec 2003: ecl lon', pc(o[:, 0]), 'lat', pc(o[:, 1]), 'r', pc(o[:, 2]))
print('2003 WN193, 27 Dec 2003: lon %.2f lat %.2f r %.2f' % helio(39.4005494, .2532439, 21.63207, 138.27593, 256.25775, np.radians(.07279)))
