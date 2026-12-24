"""Reviewer's own orbit code: barycentric N-body (Sun + 8 planet barycentres, point masses), DOP853, light time."""
import numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
AU = 149597870.7
SPKF = SPK.open('/home/user/data/jpl/de440s.bsp')
# GM in au^3/day^2 from DE440 (km^3/s^2)
GMK = {10: 132712440041.279419, 1: 22031.868551, 2: 324858.592, 3: 403503.235625, 4: 42828.375816, 5: 126712764.1, 6: 37940584.8418, 7: 5794556.4, 8: 6836527.10058}
GM = {k: v * 86400.**2 / AU**3 for k, v in GMK.items()}
def body(k, jd): return SPKF[0, k].compute(jd) / AU
def rhs(t, y):
    a = np.zeros(3)
    for k, g in GM.items():
        d = body(k, t) - y[:3]; a += g * d / np.linalg.norm(d)**3
    return np.r_[y[3:], a]
class Orbit:
    def __init__(s, state, epoch, t0, t1):
        s.ep = epoch; s.sol = []
        for te in (t0, t1):
            if abs(te - epoch) < 1e-6: s.sol.append(None); continue
            s.sol.append(solve_ivp(rhs, (epoch, te), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True))
        s.state = np.asarray(state, float)
    def pos(s, t):
        if abs(t - s.ep) < 1e-9: return s.state[:3]
        k = 0 if t < s.ep else 1
        return s.sol[k].sol(t)[:3]
    def full(s, t):
        if abs(t - s.ep) < 1e-9: return s.state
        return s.sol[0 if t < s.ep else 1].sol(t)
    def radec(s, t, obs):
        """astrometric RA, Dec (deg, ICRF) from barycentric observer position obs (au) at TDB JD t."""
        lt = 0.
        for _ in range(3):
            d = s.pos(t - lt) - obs; rho = np.linalg.norm(d); lt = rho / 173.144632674
        return np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / rho)), rho
SITES = dict(decam=(-70.80653, -30.16961, 2207.), bok=(-111.6004, 31.9629, 2071.), ztf=(-116.8597, 33.3573, 1663.), ps1=(-156.2570, 20.7070, 3048.), geo=None)
def earth(jd): return (SPKF[0, 3].compute(jd) + SPKF[3, 399].compute(jd)) / AU
def observer(mjd_utc, site):
    t = Time(mjd_utc, format='mjd', scale='utc'); jd = t.tdb.jd; o = earth(jd)
    if SITES[site] is not None:
        lon, lat, h = SITES[site]; o = o + EarthLocation.from_geodetic(lon * u.deg, lat * u.deg, h * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
    return jd, o
def elements(state, jd):
    """heliocentric ecliptic J2000 osculating elements."""
    sp = body(10, jd); sv = (body(10, jd + .01) - body(10, jd - .01)) / .02
    r = state[:3] - sp; v = state[3:] - sv; eps = np.radians(23.4392911111); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); r = R @ r; v = R @ v
    mu = GM[10]; h = np.cross(r, v); rn = np.linalg.norm(r); ev = np.cross(v, h) / mu - r / rn; e = np.linalg.norm(ev); a = 1 / (2 / rn - v @ v / mu); i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); n = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    w = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1))); w = 360 - w if ev[2] < 0 else w
    nu = np.degrees(np.arccos(np.clip(ev @ r / e / rn, -1, 1))); nu = 360 - nu if r @ v < 0 else nu
    E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(np.radians(nu) / 2)); M = np.degrees(E - e * np.sin(E)) % 360
    return dict(a=a, e=e, i=i, node=node, peri=w, M=M, q=a * (1 - e), r=rn, nu=nu)
