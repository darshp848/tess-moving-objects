"""Own ephemeris for the peak 4 review (session R). Not derived from search/ code.

Barycentric ICRF n-body: test particle under Sun, Mercury ... Neptune (planet-system barycentres,
Earth+Moon as one mass at their barycentre), positions from DE440s. Newtonian only.
Left out: relativity (Sun's 1PN term at 35 au changes the place by well below 0.01" in 8 years),
Pluto, asteroids. Light time is applied once (iterated). Places are astrometric (no aberration,
no light bending), because ZTF image coordinates are tied to catalogue star places.
Observer: Palomar (ZTF, MPC code I41), geodetic lon -116.8597, lat 33.3573, 1668 m, turned with
astropy's Earth rotation model (built-in IERS-B table; UT1 error at most ~0.1 s = 40 m = 2e-6").
"""
import numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False

BSP = '/home/user/tess-moving-objects/work/linkcache/de440s.bsp'
AU = 149597870.7
C = 173.14463267424034          # au/day
# GM in au^3/day^2, DE440 header values
GM = {10: 2.9591220828411956e-04, 1: 4.9125001948893182e-11, 2: 7.2434523326441187e-10,
      3: 8.8876924467071022e-10 + 1.0931894624024351e-11, 4: 9.5495488297258119e-11,
      5: 2.8253458252257917e-07, 6: 8.4597059933762903e-08, 7: 1.2920265649682399e-08,
      8: 1.5243573478851939e-08}
_k = None


def kern():
    global _k
    if _k is None: _k = SPK.open(BSP)
    return _k


def body(b, jd):
    return np.asarray(kern()[0, b].compute(jd)) / AU


def earth(jd):
    k = kern()
    return (np.asarray(k[0, 3].compute(jd)) + np.asarray(k[3, 399].compute(jd))) / AU


def acc(jd, r, bodies=tuple(GM)):
    a = np.zeros(3)
    for b in bodies:
        d = body(b, jd) - r
        a += GM[b] * d / np.linalg.norm(d) ** 3
    return a


class Orbit:
    """state: barycentric ICRF (au, au/day) at epoch (JD TDB). Covers jd0..jd1."""

    def __init__(self, state, epoch, jd0, jd1, bodies=tuple(GM), step=4.0):
        jd0, jd1 = min(jd0, epoch), max(jd1, epoch)
        f = lambda t, y: np.r_[y[3:], acc(epoch + t, y[:3], bodies)]
        ts, ys = [], []
        for end in (jd0 - epoch - step, jd1 - epoch + step):
            n = max(2, int(abs(end) / step) + 2)
            te = np.linspace(0, end, n)
            s = solve_ivp(f, (0, end), np.asarray(state, float), method='DOP853', rtol=1e-12, atol=1e-14, t_eval=te)
            ts.append(s.t); ys.append(s.y)
        t = np.r_[ts[0][::-1], ts[1][1:]]; y = np.c_[ys[0][:, ::-1], ys[1][:, 1:]]
        self.sp = CubicHermiteSpline(epoch + t, y[:3].T, y[3:].T)

    def pos(self, jd):
        return self.sp(jd)

    def seen(self, jd_tdb, obs):
        """Astrometric RA, Dec (deg) and distance (au) from observer positions obs (n,3) at jd_tdb (n)."""
        jd_tdb = np.atleast_1d(jd_tdb); lt = np.zeros(len(jd_tdb))
        for _ in range(4):
            d = self.pos(jd_tdb - lt) - obs
            rho = np.linalg.norm(d, axis=1); lt = rho / C
        return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / rho)), rho


PALOMAR = EarthLocation.from_geodetic(-116.8597 * u.deg, 33.3573 * u.deg, 1668 * u.m)


def observer(jd_utc, site=PALOMAR):
    """TDB JD and barycentric position (au) of the site at UTC JD. site=None: geocentre."""
    t = Time(jd_utc, format='jd', scale='utc')
    tdb = t.tdb.jd
    e = earth(tdb).T
    if site is not None:
        e = e + site.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    return tdb, e


def off(ra, de, ra0, de0):
    """Offset east, north in arcsec of (ra,de) from (ra0,de0), small angles."""
    return ((ra - ra0 + 180) % 360 - 180) * np.cos(np.radians(de0)) * 3600, (de - de0) * 3600


def elements(state, epoch):
    """Heliocentric ecliptic J2000 osculating a, e, i, node, argument of perihelion, r."""
    s = np.asarray(state, float)
    k = kern(); p, v = k[0, 10].compute_and_differentiate(epoch)
    r = s[:3] - p / AU; w = s[3:] - v / AU
    eps = np.radians(23.439291111); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r, w = R @ r, R @ w; mu = GM[10]
    h = np.cross(r, w); rn = np.linalg.norm(r); ev = np.cross(w, h) / mu - r / rn
    a = 1 / (2 / rn - w @ w / mu); e = np.linalg.norm(ev); i = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    n = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    peri = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1)))
    if ev[2] < 0: peri = 360 - peri
    return dict(a=a, e=e, i=i, node=node, peri=peri, r=rn, q=a * (1 - e))
