"""Reviewer's own orbit code. Barycentric ICRS, Sun + 8 planets (de440s) as point masses, DOP853.
Observer: Earth centre (de440s) + site offset (astropy EarthLocation, GCRS), light time iterated."""
import numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
warnings.simplefilter('ignore')
K = SPK.open('/home/user/data/jpl/de440s.bsp'); AU = 149597870.7; k2 = 0.01720209895 ** 2
GMS = dict(zip([10, 1, 2, 3, 4, 5, 6, 7, 8], np.array([1, 1 / 6023682.155592, 1 / 408523.718658, 1 / 328900.561400, 1 / 3098703.59, 1 / 1047.348625, 1 / 3497.9018, 1 / 22902.944, 1 / 19412.26]) * k2))
def body(i, jd): return K[0, i].compute(jd) / AU
def earth(jd): return (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU
from scipy.interpolate import CubicSpline
_T = np.arange(2458290., 2461510., .25); _IDS = list(GMS); _GM = np.array([GMS[i] for i in _IDS])
_SP = CubicSpline(_T, np.stack([body(i, _T).T for i in _IDS], 1))        # (time, body, 3)
def acc(t, y):
    d = y[:3] - _SP(t); a = -(_GM[:, None] * d / (np.linalg.norm(d, axis=1) ** 3)[:, None]).sum(0)
    return np.r_[y[3:], a]
class Orbit:
    def __init__(self, state, jd0, span=(2458300., 2461500.)):
        self.s = np.asarray(state, float); self.jd0 = jd0
        self.f = solve_ivp(acc, (jd0, span[1]), self.s, method='DOP853', rtol=1e-10, atol=1e-12, dense_output=True).sol if span[1] > jd0 else None
        self.b = solve_ivp(acc, (jd0, span[0]), self.s, method='DOP853', rtol=1e-10, atol=1e-12, dense_output=True).sol if span[0] < jd0 else None
    def pos(self, jd): return (self.f if jd >= self.jd0 else self.b)(jd)[:3]
    def radec(self, jd_tdb, obs):
        lt = 0.
        for _ in range(3): d = self.pos(jd_tdb - lt) - obs; lt = np.linalg.norm(d) / 173.144632674
        n = d / np.linalg.norm(d); return np.degrees(np.arctan2(n[1], n[0])) % 360, np.degrees(np.arcsin(n[2])), np.linalg.norm(d)
CTIO = EarthLocation.from_geodetic(-70.80653 * u.deg, -30.16606 * u.deg, 2207 * u.m)   # Blanco
def site_obs(mjd_utc, loc=CTIO):
    t = Time(mjd_utc, format='mjd', scale='utc'); jd = t.tdb.jd
    g = loc.get_gcrs_posvel(t)[0].xyz.to(u.au).value if loc is not None else 0.
    return jd, earth(jd) + g
def elements(state, jd):
    s = np.array(state) - np.r_[body(10, jd), K[0, 10].compute_and_differentiate(jd)[1] / AU]   # heliocentric
    eps = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r, v = R @ s[:3], R @ s[3:]; rn = np.linalg.norm(r); h = np.cross(r, v); E = v @ v / 2 - k2 / rn
    a = -k2 / 2 / E; ev = np.cross(v, h) / k2 - r / rn; e = np.linalg.norm(ev); i = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    n = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    w = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1))); w = 360 - w if ev[2] < 0 else w
    return dict(a=a, e=e, i=i, node=node, peri=w, q=a * (1 - e), r=rn)
