"""Reviewer's own propagator and topocentric places. No code from the claim."""
import numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.utils import iers
from astropy.coordinates import EarthLocation
import astropy.units as u
iers.conf.auto_download = False; iers.conf.auto_max_age = None
K = SPK.open('/home/user/work/de440s.bsp')
AU = 149597870.7; C = 173.144632674
GMK = {10: 132712440041.93938, 1: 22031.868551, 2: 324858.592, 3: 403503.235502, 4: 42828.375816,
       5: 126712764.1, 6: 37940584.8418, 7: 5794556.4, 8: 6836527.10058, 9: 975.5}
BOD = list(GMK); GM = np.array([GMK[b] for b in BOD]) * 86400.0**2 / AU**3
CTIO = EarthLocation(lon=-70.81489 * u.deg, lat=-30.16606 * u.deg, height=2215 * u.m)

def bpos(b, jd):
    return np.asarray(K[0, b].compute(jd)) / AU

def rhs(t, y):
    a = np.zeros(3)
    for b, g in zip(BOD, GM):
        d = bpos(b, t) - y[:3]; a += g * d / np.dot(d, d)**1.5
    return np.r_[y[3:], a]

def prop(state, t0, ts):
    """dense solution over [min,max]; returns function t -> state (barycentric ICRF, au, au/d)"""
    lo, hi = min(t0, np.min(ts)) - 1, max(t0, np.max(ts)) + 1
    sols = []
    for end in (lo, hi):
        sols.append(solve_ivp(rhs, (t0, end), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True))
    def f(t):
        s = sols[0] if t < t0 else sols[1]
        return s.sol(t)
    return f

def earth(jd):
    return (np.asarray(K[0, 3].compute(jd)) + np.asarray(K[3, 399].compute(jd))) / AU

def site_bary(mjd_utc):
    """barycentric ICRF position of CTIO (au) and TDB JD"""
    t = Time(mjd_utc, format='mjd', scale='utc')
    jd = t.tdb.jd
    p, _ = CTIO.get_gcrs_posvel(t)
    return earth(jd) + p.xyz.to_value(u.au), jd

def radec(f, obs, jd):
    lt = 0.0
    for _ in range(4):
        d = f(jd - lt)[:3] - obs; r = np.linalg.norm(d); lt = r / C
    return np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / r)), r

def places(state, t0, obs_list):
    """obs_list: list of (obs_xyz, jd_tdb)"""
    f = prop(np.asarray(state, float), t0, np.array([o[1] for o in obs_list]))
    return [radec(f, o, jd) for o, jd in obs_list]
