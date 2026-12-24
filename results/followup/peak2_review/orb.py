"""Reviewer's own orbit code. n-body (Sun + 8 planet systems, DE440s), light time, topocentric."""
import numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
K = SPK.open('/home/user/tess_cache/known/de440s.bsp')
AU = 149597870.7
# GM in au^3/day^2 (DE440)
GM = {10: 2.9591220828411956e-04, 1: 4.9125001948893182e-11, 2: 7.2434523326441187e-10, 3: 8.9970113929473466e-10,
      4: 9.5495488297258119e-11, 5: 2.8253458252257917e-07, 6: 8.4597059933762903e-08, 7: 1.2920265649682399e-08, 8: 1.5243573478851939e-08}
SITES = {'I41': (243.14022, 0.836322, 0.546875), 'G37': (248.57779, 0.822900, 0.566927), 'V00': (248.39981, 0.849456, 0.526492),
         'W84': (289.19358, 0.865572, -0.499793), 'F51': (203.74409, 0.936241, 0.351543), '568': (204.5278, 0.94171, 0.33725), '500': (0, 0, 0)}
RE = 6378.137
def body(i, jd):
    return K[0, i].compute(jd) / AU
def acc(t, y):
    r = y[:3]; a = np.zeros(3)
    for i, gm in GM.items():
        d = body(i, t) - r; a += gm * d / np.dot(d, d)**1.5
    return np.concatenate([y[3:], a])
def integrate(state, t0, t1, t2):
    """dense solutions backwards and forwards from t0 covering [t1,t2] (JD TDB)"""
    sols = []
    for te in (t1, t2):
        sols.append(solve_ivp(acc, (t0, te), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True, max_step=20.).sol)
    def f(t):
        t = np.atleast_1d(t); out = np.empty((6, len(t)))
        m = t < t0
        if m.any(): out[:, m] = sols[0](t[m])
        if (~m).any(): out[:, ~m] = sols[1](t[~m])
        return out
    return f
def earth(jd):
    return (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU
def observer(jd_utc, site):
    """barycentric ICRF position (au) of the site and TDB JD"""
    t = Time(np.atleast_1d(jd_utc), format='jd', scale='utc'); tdb = t.tdb.jd
    e = earth(tdb)
    lon, c, s = SITES[site]
    if c or s:
        loc = EarthLocation.from_geocentric(c * RE * np.cos(np.radians(lon)), c * RE * np.sin(np.radians(lon)), s * RE, unit=u.km)
        p, _ = loc.get_gcrs_posvel(t); e = e + p.xyz.to_value(u.au)
    return e, tdb
def radec(f, jd_utc, site):
    o, tdb = observer(jd_utc, site); lt = np.zeros(len(tdb))
    for _ in range(4):
        d = f(tdb - lt)[:3] - o; rho = np.linalg.norm(d, axis=0); lt = rho / 173.14463267424
    return np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / rho)), rho
def elements(state, jd):
    """heliocentric osculating elements, J2000 ecliptic"""
    s = K[0, 10].compute_and_differentiate(jd); r = state[:3] - s[0] / AU; v = state[3:] - s[1] / AU
    eps = np.radians(23.4392911111); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r = R @ r; v = R @ v; mu = GM[10]; h = np.cross(r, v); rn = np.linalg.norm(r)
    ev = np.cross(v, h) / mu - r / rn; e = np.linalg.norm(ev); a = 1 / (2 / rn - v @ v / mu)
    i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); n = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    w = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1)));  w = 360 - w if ev[2] < 0 else w
    nu = np.arccos(np.clip(ev @ r / e / rn, -1, 1)); nu = 2 * np.pi - nu if r @ v < 0 else nu
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); M = np.degrees(E - e * np.sin(E)) % 360
    return dict(a=a, e=e, i=i, node=node, peri=w, M=M, q=a * (1 - e), r=rn, P=a**1.5)
def parse_mpc_date(s):
    y, m, d = s.split(); d = float(d); return Time(f'{y}-{m}-{int(d):02d}', scale='utc').jd + d % 1
def sex(ra, dec):
    h = [float(x) for x in ra.split()]; d = [float(x) for x in dec.replace('+', '').replace('-', '').split()]
    return 15 * (h[0] + h[1] / 60 + h[2] / 3600), (-1 if dec.strip()[0] == '-' else 1) * (d[0] + d[1] / 60 + d[2] / 3600)
