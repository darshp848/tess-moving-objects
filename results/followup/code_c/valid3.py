# isolate the orbit code: feed exact JPL positions (seen from TESS) through the same line reduction, predict DECam, compare with JPL at 807
from orb import *; import archives as A; from astropy.time import Time
for name, r in (('DES=C/2012 F3;CAP', 10.58), ('670321', 18.58), ('54598', None)):
    ts = np.linspace(2458382.06, 2458409.35, 9); j = A.jpl_radec(name, ts - 69.184 / 86400 - 2400000.5, '500@-95'); u_ = link.unit(j[:, 0], j[:, 1]); f = link.frame_at(*j[4, :2]); y = link.plane(u_, f)
    k = np.polyfit(ts - ts.mean(), y, 1); w = f[2] + k[1] @ f[:2]; w /= np.linalg.norm(w)
    t = dict(id='x', sector=3, line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(w[1], w[0])) % 360), dec=float(np.degrees(np.arcsin(w[2]))), rate_ra=k[0][0] * link.AS, rate_dec=k[0][1] * link.AS, sigma_pos=.1, sigma_rate=.01))
    D, P, el = cloud(t, 1500); true = j[4, 2]
    for d in ('2018-09-22T06:27:24', '2018-10-04T06:00:00', '2018-10-19T05:41:43'):
        m = Time(d).mjd; J = A.jpl_radec(name, [m], '807')[0]; s = sky(D, P, [m], 'decam')[:, 0]; q = (s - J[:2]) * 3600 * [np.cos(np.radians(J[1])), 1]
        rr = r or 0; w = abs(el[:, 1] - rr) < .3; i = np.hypot(*q.T).argmin(); print(name, d, 'true r', q[w].mean(0).round(1), q[w].std(0).round(1), 'nearest', q[i].round(1), 'its r', el[i, 1].round(2))
