"""Archive hunt (session A): n-body ephemeris for many orbits at once, observatory places, sky places with light time.
Units au, day; ICRS equatorial, barycentric; dynamics in JD TDB. DE440s for the Sun and planets."""
import math, os, numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as U
iers.conf.auto_download = False; iers.conf.auto_max_age = None; warnings.filterwarnings('ignore')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
K = SPK.open(os.path.join(ROOT, 'work/linkcache/de440s.bsp')); AU = 149597870.7; C = 173.1446326847; GM = 0.01720209894846 ** 2; AS = math.pi / 648000
BOD = [(10, 1.), (1, 1 / 6023657.9), (2, 1 / 408523.72), (3, 1 / 328900.56), (4, 1 / 3098703.6), (5, 1 / 1047.348625), (6, 1 / 3497.9018), (7, 1 / 22902.944), (8, 1 / 19412.26)]
eps = math.radians(84381.448 / 3600); ROT = np.array([[1, 0, 0], [0, math.cos(eps), math.sin(eps)], [0, -math.sin(eps), math.cos(eps)]])
# longitude east (deg), rho cos phi', rho sin phi' (MPC ObsCodes list)
SITES = {'geo': None, '691': (248.39962, .849471, .526482), 'G96': (249.21128, .845107, .533611), 'V00': (248.39981, .849456, .526492), 'I41': (243.140213, .836325, .546877), 'W84': (289.193580, .865572, -.499793), '568': (204.527800, .941706, .337204), 'F51': (203.744100, .936235, .351547),
         'T09': (204.523990, .941706, .337234), '950': (342.117600, .877710, .478130), '645': (254.179420, .841639, .538556), '309': (289.596930, .909934, -.414350), 'W89': (289.234, .8655, -.4998), '695': (248.405300, .849504, .526058), 'G37': (248.577490, .822887, .566916)}


def body(b, jd): return np.moveaxis(np.asarray(K[0, b].compute(np.asarray(jd, float))) / AU, 0, -1)
def bodyv(b, jd):
    p, v = K[0, b].compute_and_differentiate(np.asarray(jd, float)); return np.moveaxis(np.asarray(p) / AU, 0, -1), np.moveaxis(np.asarray(v) / AU, 0, -1)
def utc2tdb(jd): return Time(np.asarray(jd, float), format='jd', scale='utc').tdb.jd


def observer(jdutc, site='geo'):
    """Barycentric place of the observer, ICRS axes, (n, 3)."""
    j = np.atleast_1d(np.asarray(jdutc, float)); t = utc2tdb(j); X = body(3, t) + np.moveaxis(np.asarray(K[3, 399].compute(t)) / AU, 0, -1); s = SITES[site]
    if s:
        lo = math.radians(s[0]); R = 6378.137; loc = EarthLocation.from_geocentric(R * s[1] * math.cos(lo), R * s[1] * math.sin(lo), R * s[2], U.km)
        X = X + loc.get_gcrs_posvel(Time(j, format='jd', scale='utc'))[0].xyz.to_value(U.au).T
    return X


def integrate(S, t0, lo, hi, rtol=1e-11):
    """S (n, 6) barycentric states at JD TDB t0. Returns f(t) -> (n, len(t), 3)."""
    S = np.atleast_2d(np.asarray(S, float)); n = len(S)
    def acc(t, y):
        y = y.reshape(6, n); a = np.zeros((3, n))
        for b, m in BOD: d = y[:3] - body(b, t)[:, None]; a -= GM * m * d / (d * d).sum(0) ** 1.5
        return np.r_[y[3:], a].ravel()
    y0 = S.T.ravel(); fw = solve_ivp(acc, (t0, max(hi, t0) + 30), y0, method='DOP853', rtol=rtol, atol=1e-13, dense_output=True, max_step=200); bw = solve_ivp(acc, (t0, min(lo, t0) - 30), y0, method='DOP853', rtol=rtol, atol=1e-13, dense_output=True, max_step=200)
    def f(t):
        t = np.atleast_1d(np.asarray(t, float)); o = np.empty((3 * n, len(t))); m = t >= t0
        if m.any(): o[:, m] = fw.sol(t[m])[:3 * n]
        if (~m).any(): o[:, ~m] = bw.sol(t[~m])[:3 * n]
        return o.reshape(3, n, -1).transpose(1, 2, 0)
    return f


def sky(f, jdutc, site='geo', full=False):
    """RA, Dec (deg) (n, T) astrometric; with full also distance and heliocentric distance."""
    j = np.atleast_1d(np.asarray(jdutc, float)); t = utc2tdb(j); ob = observer(j, site); lt = np.full(len(j), .2)
    for _ in range(3): d = f(t - lt) - ob; D = np.linalg.norm(d, axis=2); lt = np.median(D, 0) / C
    # each orbit has its own light time: first-order correction
    h = .01; v = (f(t - lt + h) - f(t - lt - h)) / 2 / h; d = d + v * (lt[None] - D / C)[..., None]; D = np.linalg.norm(d, axis=2)
    ra, de = np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360, np.degrees(np.arcsin(d[..., 2] / D))
    return (ra, de, D, np.linalg.norm(d + ob - body(10, t - lt), axis=2)) if full else (ra, de)


def elements(S, t0):
    """Heliocentric ecliptic elements of one barycentric state."""
    p, v = bodyv(10, t0); r = ROT @ (np.asarray(S[:3]) - p); w = ROT @ (np.asarray(S[3:]) - v); h = np.cross(r, w); R = np.linalg.norm(r); a = 1 / (2 / R - w @ w / GM); ev = np.cross(w, h) / GM - r / R; e = np.linalg.norm(ev); n = np.array([-h[1], h[0], 0.]); H = np.linalg.norm(h)
    pe = math.atan2(np.cross(n, ev) @ h / H, n @ ev); E = math.atan2(r @ w / math.sqrt(GM * a), 1 - R / a) if a > 0 else np.nan
    return dict(a=a, e=e, i=math.degrees(math.acos(h[2] / H)), node=math.degrees(math.atan2(n[1], n[0])) % 360, peri=math.degrees(pe) % 360, M=math.degrees(E - e * math.sin(E)) % 360, r=R, q=a * (1 - e))


def cov(ra, de, k=0):
    """Median place and covariance (arcsec^2, E N) of a cloud of places (n,)."""
    r0, d0 = np.median(ra), np.median(de); c = math.cos(math.radians(d0)); return r0, d0, np.cov(np.array([((ra - r0 + 180) % 360 - 180) * c, de - d0]) * 3600)
