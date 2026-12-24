"""Reviewer's own propagator: barycentric ICRF state, Sun + 8 planets (DE440s), DOP853. Topocentric astrometric places."""
import numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.auto_max_age = None
warnings.filterwarnings('ignore')
K = SPK.open('/home/user/work/de440s.bsp')
AU = 149597870.7; C = 173.144632674
GMS = 0.00029591220828411951
BOD = [(10, 1.0), (1, 1/6023600.), (2, 1/408523.71), (3, 1/328900.56), (4, 1/3098708.), (5, 1/1047.3486), (6, 1/3497.898), (7, 1/22902.98), (8, 1/19412.24)]
def bpos(b, t): return K[0, b].compute(t) / AU
def acc(t, s):
    a = np.zeros(3)
    for b, m in BOD:
        d = bpos(b, t) - s[:3]; a += GMS * m * d / np.dot(d, d) ** 1.5
    return np.r_[s[3:], a]
class Orbit:
    def __init__(self, state, epoch, t0=2457300., t1=2461500.):
        self.f = solve_ivp(acc, (epoch, t1), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol
        self.b = solve_ivp(acc, (epoch, t0), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol
        self.e = epoch
    def at(self, t): return (self.f if t >= self.e else self.b)(t)
def earth(t): return (K[0, 3].compute(t) + K[3, 399].compute(t)) / AU
def site(mjd_utc, lon, lat, h):
    """returns (jd_tdb, barycentric observer position au)"""
    T = Time(mjd_utc, format='mjd', scale='utc'); jd = T.tdb.jd
    if lon is None: return jd, earth(jd)
    g = EarthLocation(lon=lon*u.deg, lat=lat*u.deg, height=h*u.m).get_gcrs_posvel(T)[0].xyz.to(u.au).value
    return jd, earth(jd) + g
KP = (-111.6004, 31.9633, 2071.)      # Bok / Mayall, Kitt Peak
def place(orb, mjd_utc, loc=KP):
    jd, o = site(mjd_utc, *loc) if loc is not None else site(mjd_utc, None, None, None)
    lt = 0.
    for _ in range(4):
        d = orb.at(jd - lt)[:3] - o; r = np.linalg.norm(d); lt = r / C
    return np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / r)), r
def place_from(orb, jd_tdb, o):
    lt = 0.
    for _ in range(4):
        d = orb.at(jd_tdb - lt)[:3] - o; r = np.linalg.norm(d); lt = r / C
    return np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / r)), r
