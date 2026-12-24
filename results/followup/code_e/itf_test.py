"""The unlinked tracklet P10IKok (F51, 2018-08-07) against the orbit cloud of the S1 1-3 peak, and the chance of such a tracklet."""
import numpy as np, cloud as c, sys
sys.path.insert(0, '/root/work/fu13/b/tools/b'); import archives as A
from search import known, orbit
from astropy.time import Time
A.SITES['f51'] = (20.7072, -156.2558, 3055.)
def site(jd): m = jd - 2400000.5 - 69.184 / 86400; return known.eph()[0, 3].compute(jd) / known.AU + known.eph()[3, 399].compute(jd) / known.AU + A.topo('f51', (float(m),))[0]
O = [(7.44970, 22 + 10 / 60 + 6.288 / 3600, 27 + 48 / 60 + 32.84 / 3600), (7.46109, 22 + 10 / 60 + 6.088 / 3600, 27 + 48 / 60 + 35.50 / 3600), (7.47245, 22 + 10 / 60 + 5.867 / 3600, 27 + 48 / 60 + 38.33 / 3600), (7.48380, 22 + 10 / 60 + 5.634 / 3600, 27 + 48 / 60 + 41.28 / 3600)]
mjd = np.array([Time('2018-08-01').mjd + o[0] - 1 for o in O]); ra = np.array([o[1] * 15 for o in O]); de = np.array([-o[2] for o in O])
if __name__ == '__main__':
    S, h = c.load('q1', n=4000); print(h['id'], {k: c.pc(S['el'][k]) for k in ('r', 'a', 'e', 'i', 'q')}, 'delta', c.pc(S['delta']), 'chi min', S['chi_min'])
    P = c.places(S, mjd + 2400000.5 + 69.184 / 86400, site); cd = np.cos(np.radians(de[0])); X = np.array([((p[0] - a) * cd * 3600, (p[1] - d) * 3600) for p, a, d in zip(P, ra, de)])
    t = (mjd - mjd.mean()) * 24; vo = [np.polyfit(t, ra * cd * 3600, 1)[0], np.polyfit(t, de * 3600, 1)[0]]; vm = np.array([np.polyfit(t, np.array([p[j] * f for p in P]) * 3600, 1)[0] for j, f in ((0, cd), (1, 1.))])
    print('cloud minus tracklet, middle: E %.1f +- %.1f N %.1f +- %.1f arcsec' % (np.median(X[1, 0]), X[1, 0].std(), np.median(X[1, 1]), X[1, 1].std())); print('rate arcsec/h: tracklet', np.round(vo, 2), 'cloud', np.median(vm, 1).round(2), '+-', vm.std(1).round(3))
    r = lambda i, v: ((i, np.round(np.array(v), 2).tolist())); print('residual of the 4 positions from a line (arcsec)', np.round([ra * cd * 3600 - np.polyval(np.polyfit(t, ra * cd * 3600, 1), t), de * 3600 - np.polyval(np.polyfit(t, de * 3600, 1), t)], 2).tolist())
    z = np.load('/root/work/kd/itf.npz'); tt = z['t'] - 2457000; g = (tt > 1325) & (tt < 1353.5) & (z['dt'] > .01) & (z['dt'] < 1); u = known.sky2unit(z['ra'][g], z['dec'][g]).T; tr, _ = c.track('s0001_1_3', 676.8); T = np.array(tr['btjd']); U = np.array([known.sky2unit(a, b) for a, b in zip(tr['ra'], tr['dec'])])
    n = U[4] / np.linalg.norm(U[4]); near = u @ n > np.cos(np.radians(14)); u = u[near]; q = {k: z[k][g][near] for k in ('t', 'vx', 'vy', 'dt', 'mag')}; q['t'] = q['t'] - 2457000; print('tracklets within 14 deg during the sector', len(u))
    from scipy.interpolate import CubicSpline
    F = CubicSpline(T, U); w = F(q['t']); w1 = F(q['t'] + .5) - F(q['t'] - .5); w /= np.linalg.norm(w, axis=1)[:, None]; e = np.cross([0, 0, 1.], n); e /= np.linalg.norm(e); nn = np.cross(n, e); px = 206264.8; vx, vy = w1 @ e * px, w1 @ nn * px; x, y = (u - w) @ e * px, (u - w) @ nn * px
    err = .6 / np.maximum(q['dt'], .003); dv = np.hypot(q['vx'] - vx, q['vy'] - vy); print('velocity limits: tool D and |dv| < 25 arcsec/day'); C = 0; res = []
    rng = np.random.default_rng(0); sh = rng.uniform(-6 * 3600, 6 * 3600, (4000, 2))
    for nm, ok in (('tool D rule', dv < np.hypot(err, 40 + .15 * 369)), ('dv < 40 arcsec/day', dv < 40)):
        a, b = x[ok], y[ok]; N = [(np.hypot(a - s[0], b - s[1]) < 38.2).sum() for s in np.r_[[[0, 0]], sh]]; print(nm, ': tracklets with this velocity', ok.sum(), 'on the track', N[0], '; shifted tracks with one or more within 38 arcsec %.4f' % np.mean(np.array(N[1:]) > 0))
