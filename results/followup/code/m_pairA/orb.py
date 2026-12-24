"""Pair A: own n-body predictor (Sun + 8 planets of DE440s, RK4, vectorised over the cloud) for places seen from CTIO, the Earth's centre or TESS.
State: barycentric ICRF position and velocity (au, au/day) at T0 = JD 2458339.5 TDB."""
import numpy as np, warnings
from jplephem.spk import SPK
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.auto_max_age = None; warnings.filterwarnings('ignore')
AU = 149597870.7; C = 173.144632674; GMS = 0.00029591220828411951; T0 = 2458339.5
K = SPK.open('/home/user/pairA_data/linker/work/linkcache/de440s.bsp')
GM = GMS * np.array([1, 1/6023657.9, 1/408523.72, 1/328900.56, 1/3098703.6, 1/1047.348625, 1/3497.9018, 1/22902.944, 1/19412.26])
SITE = EarthLocation.from_geodetic(-70.80650 * u.deg, -30.16967 * u.deg, 2241 * u.m)


def bodies(t): return np.array([K[0, i].compute(t) for i in (10, 1, 2, 3, 4, 5, 6, 7, 8)]) / AU


def acc(x, B):
    g = np.zeros_like(x)
    for m, b in zip(GM, B): r = x - b; g -= m * r / ((r * r).sum(-1) + 1e-9)[:, None]**1.5
    return g


def states(X, V, ts, h=4.):
    """X, V (n,3) at T0 -> positions and velocities (n, len(ts), 3) at times ts (TDB)."""
    ts = np.asarray(ts, float); P = np.empty((len(X), len(ts), 3)); W = P.copy()
    for sg in (1, -1):
        w = np.where((ts >= T0) if sg == 1 else (ts < T0))[0]
        if not len(w): continue
        w = w[np.argsort(sg * ts[w])]; t, x, v = T0, X.copy(), V.copy(); b0 = bodies(t)
        for j in w:
            n = int(np.ceil(abs(ts[j] - t) / h)); dt = (ts[j] - t) / max(n, 1)
            b0 = bodies(t)
            for _ in range(n):
                bm, b1 = bodies(t + dt / 2), bodies(t + dt)
                a1 = acc(x, b0); a2 = acc(x + dt / 2 * v, bm); a3 = acc(x + dt / 2 * v + dt * dt / 4 * a1, bm); a4 = acc(x + dt * v + dt * dt / 2 * a2, b1)
                x = x + dt * v + dt * dt / 6 * (a1 + a2 + a3); v = v + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4); t += dt; b0 = b1
            t = ts[j]; P[:, j], W[:, j] = x, v
    return P, W


def ctio(jd_utc):
    t = Time(np.atleast_1d(jd_utc), format='jd', scale='utc'); tt = t.tdb.jd; e = (K[0, 3].compute(tt) + K[3, 399].compute(tt)).T / AU
    return tt, e + SITE.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T


def geo(jd_utc):
    t = Time(np.atleast_1d(jd_utc), format='jd', scale='utc'); tt = t.tdb.jd; return tt, (K[0, 3].compute(tt) + K[3, 399].compute(tt)).T / AU


def seen(X, V, tt, O):
    """Astrometric RA, Dec (deg), distance (n, len(tt)); light time included."""
    P, W = states(X, V, tt); d = P - O; lt = np.linalg.norm(d, axis=-1) / C
    for _ in range(3): d = P - W * lt[..., None] - O; lt = np.linalg.norm(d, axis=-1) / C
    D = lt * C; return np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360, np.degrees(np.arcsin(d[..., 2] / D)), D


def ell(ra, dec):
    """median place, offsets E,N in arcsec, covariance"""
    r0 = np.median(ra); d0 = np.median(dec); e = np.c_[(ra - r0) * np.cos(np.radians(d0)), dec - d0] * 3600; return r0, d0, e, np.cov(e.T)


def elements(X, V):
    B = bodies(T0)[0]; b1 = bodies(T0 + .5)[0]; b0 = bodies(T0 - .5)[0]; x = X - B; v = V - (b1 - b0); r = np.linalg.norm(x, axis=1); h = np.cross(x, v); E = (v * v).sum(1) / 2 - GMS / r; ev = np.cross(v, h) / GMS - x / r[:, None]; e = np.linalg.norm(ev, axis=1); ep = np.radians(23.4392911)
    R = np.array([[1, 0, 0], [0, np.cos(ep), np.sin(ep)], [0, -np.sin(ep), np.cos(ep)]]); H = h @ R.T
    return dict(r=r, a=-GMS / 2 / E, e=e, q=(h * h).sum(1) / GMS / (1 + e), i=np.degrees(np.arccos(H[:, 2] / np.linalg.norm(H, axis=1))), node=np.degrees(np.arctan2(H[:, 0], -H[:, 1])) % 360, vr=(x * v).sum(1) / r, ratio=(v * v).sum(1) * r / 2 / GMS)
