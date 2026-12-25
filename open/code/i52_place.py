"""Place, motion and width of the source found by i52_sum.py: sum in halves and thirds, Gaussian fit on the unfiltered sum. Arguments as i52_sum.py."""
import sys, json, runpy, numpy as np
src = open('i52_sum.py').read().split("if __name__ == '__main__':")[0]; exec(src)
from scipy.optimize import least_squares; from astropy.time import Time
P = json.load(open(out))['peaks'][0]; X0, Y0 = W0.all_world2pix(P['ra'], P['dec'], 0)
def summed(sub, vx=0., vy=0.):
    N = np.zeros((41, 41)); D = N.copy(); v, u = np.mgrid[-20:21, -20:21]; t0 = T.mean()
    for k in sub:
        far = abs(T - T[k]) * 1440 > GAP; w = (1 / sd[far] ** 2)[:, None, None] * ~B[far]; S = (A[far] * w).sum(0) / np.maximum(w.sum(0), 1e-9); d = A[k] - S; d -= np.median(d[~hot]); iv = (~B[k]) / (sd[k] ** 2 + np.clip(S, 0, None) / 2.6 + (.05 * S) ** 2); co = [v + Y0 + my[k] + vy * (T[k] - t0), u + X0 + mx[k] + vx * (T[k] - t0)]; N += map_coordinates(d * iv, co, order=1); D += map_coordinates(iv, co, order=1)
    return N / D, 1 / np.sqrt(D)
v, u = np.mgrid[-20:21, -20:21]; C = np.hypot(u, v) < 7
def gfit(q, e, fix=None):
    f = lambda p: ((p[0] * np.exp(-((u - p[1]) ** 2 + (v - p[2]) ** 2) / 2 / (p[3] if fix is None else fix) ** 2) + p[4] - q) / e)[C]; r = least_squares(f, [q[18:23, 18:23].max(), 0, 0, 1.2, 0]); c = np.linalg.pinv(r.jac.T @ r.jac); return r.x, np.sqrt(np.diag(c))
n_ = len(T); st = []
for k in iso[:40]:
    a = np.median(A, 0)[int(round(sy[k])) - 20:int(round(sy[k])) + 21, int(round(sx[k])) - 20:int(round(sx[k])) + 21]
    if a.shape == (41, 41): x = gfit(a, 1.)[0]; st.append((abs(x[3]), x[1] + round(sx[k]) - sx[k], x[2] + round(sy[k]) - sy[k]))
st = np.array(st); ms = np.median(st, 0); print('stars: sigma px %.2f' % ms[0], 'tie px', ms[1:].round(3), 'scatter', (1.48 * np.median(abs(st - ms), 0)).round(3)[1:], len(st)); q, e = summed(range(n_)); p, s = gfit(q, e); print('source sigma px %.2f +- %.2f' % (p[3], s[3]), 'ratio to stars %.2f' % (p[3] / ms[0]), 'S/N of height %.1f' % (p[0] / s[0]), 'G %.2f' % (zp - 2.5 * np.log10(2 * np.pi * p[0] * p[3] ** 2)))
x, y = X0 + p[1] - ms[1], Y0 + p[2] - ms[2]; ra, de = W0.all_pix2world(x, y, 0); er = np.hypot(np.hypot(s[1], s[2]) / 2 ** .5 * SC, .1); tm = T.mean(); print('PLACE', tm, Time(tm, format='mjd').isot, '%.6f %.6f' % (ra, de), '+- %.2f' % er); sub = np.array_split(np.arange(n_), 4); O = []
for z in sub: q, e = summed(z); a, b = gfit(q, e, p[3]); O.append((T[z].mean(), a[1] * SC, b[1] * SC, a[2] * SC, b[2] * SC, a[0] / b[0])); print('quarter', np.round(O[-1][1:], 2))
O = np.array(O); t = (O[:, 0] - tm) * 24; f = [np.polyfit(t, O[:, i], 1, w=1 / O[:, i + 1], cov='unscaled') for i in (1, 3)]; ax = lambda q: q; print('extra motion px-x, px-y arcsec/h', [(round(a[0][0], 2), round(np.sqrt(a[1][0, 0]), 2)) for a in f], 'predicted motion', round((px[-1] - px[0]) * SC / (T[-1] - T[0]) / 24, 2), round((py[-1] - py[0]) * SC / (T[-1] - T[0]) / 24, 2))
json.dump(dict(mjd=tm, ra=float(ra), dec=float(de), err=float(er), width_ratio=float(p[3] / ms[0])), open(out.replace('.json', '_place.json'), 'w')); np.save(out.replace('.json', '_stamp.npy'), summed(range(n_))[0])
