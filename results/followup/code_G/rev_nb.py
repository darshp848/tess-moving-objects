"""Reviewer's own n-body code (written without reading nb.py, p2_orb.py or search/orbit.py).
Test particle under Sun + Mercury..Neptune (EMB as one body) + Pluto, positions from DE440s, barycentric ICRF, au and days (TDB).
Observer: Cerro Tololo through astropy (GCRS position added to the geocentre), light-time corrected astrometric RA, Dec."""
import numpy as np, json, sys
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'
K = SPK.open('/home/user/tess-moving-objects/work/linkcache/de440s.bsp')
AU = 149597870.7; C = 299792.458 * 86400 / AU
GM = {10: 2.9591220828411956e-04, 1: 4.9125001948893182e-11, 2: 7.2434523326441187e-10, 3: 8.9970113929473466e-10, 4: 9.5495488297258119e-11,
      5: 2.8253458252257917e-07, 6: 8.4597059933762903e-08, 7: 1.2920265649682399e-08, 8: 1.5243573478851939e-08, 9: 2.1750964648933581e-12}
SEG = {b: K[0, b] for b in GM}
EPS = np.radians(84381.448 / 3600)
def body(b, jd): return SEG[b].compute(jd) / AU
def acc(t, y):
    r = y[:3]; a = np.zeros(3)
    for b, g in GM.items():
        d = body(b, t) - r; a += g * d / np.dot(d, d)**1.5
    return np.concatenate([y[3:], a])
def prop(y0, t0, ts):
    """State at TDB JDs ts (any order) from state y0 at t0. Returns function t -> state."""
    lo, hi = min(min(ts), t0) - 1, max(max(ts), t0) + 1; S = []
    for end in (lo, hi):
        S.append(solve_ivp(acc, (t0, end), y0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol)
    return lambda t: (S[0] if t < t0 else S[1])(t)
LOC = EarthLocation.from_geodetic(-70.81489 * u.deg, -30.16606 * u.deg, 2215 * u.m)
def ctio(mjd_utc):
    """TDB JD and barycentric ICRF position (au) of Cerro Tololo at UTC MJDs."""
    t = Time(np.atleast_1d(mjd_utc), format='mjd', scale='utc'); jd = t.tdb.jd1 + t.tdb.jd2
    p, v = LOC.get_gcrs_posvel(t); top = p.xyz.to_value(u.au).T
    geo = np.array([(K[0, 3].compute(j) + K[3, 399].compute(j)) / AU for j in jd])
    return jd, geo + top
def radec(y0, t0, jd, obs):
    f = prop(y0, t0, jd); o = []
    for j, O in zip(jd, obs):
        lt = 0
        for _ in range(3):
            d = f(j - lt)[:3] - O; lt = np.linalg.norm(d) / C
        o.append((np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))))
    return np.array(o)
def resid(y0, t0, jd, obs, ra, de):
    """Residuals observed - computed in arcsec: (E, N) per row."""
    c = radec(y0, t0, jd, obs); return np.c_[(ra - c[:, 0]) * np.cos(np.radians(de)), de - c[:, 1]] * 3600
SC = np.array([1, 1, 1, 1e-4, 1e-4, 1e-4])
def fit(y0, t0, jd, obs, ra, de, sig):
    fn = lambda p: (resid(p * SC, t0, jd, obs, ra, de) / sig[:, None]).ravel()
    r = least_squares(fn, y0 / SC, x_scale='jac', xtol=1e-14, ftol=1e-14, gtol=1e-14, diff_step=1e-7)
    J = r.jac / SC[None, :]; cov = np.linalg.pinv(J.T @ J)
    return r.x * SC, cov, 2 * r.cost
def elements(y, t):
    """Heliocentric ecliptic J2000 osculating elements a, e, i, node, argperi, M (deg), q, r."""
    s = SEG[10].compute_and_differentiate(t); r = y[:3] - s[0] / AU; v = y[3:] - s[1] / AU
    R = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]]); r = R @ r; v = R @ v
    mu = GM[10]; h = np.cross(r, v); rn = np.linalg.norm(r); ev = np.cross(v, h) / mu - r / rn; e = np.linalg.norm(ev)
    a = 1 / (2 / rn - v @ v / mu); i = np.arccos(h[2] / np.linalg.norm(h)); n = np.array([-h[1], h[0], 0]); Om = np.arctan2(n[1], n[0]) % (2 * np.pi)
    w = np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1)); w = 2 * np.pi - w if ev[2] < 0 else w
    nu = np.arccos(np.clip(ev @ r / e / rn, -1, 1)); nu = 2 * np.pi - nu if r @ v < 0 else nu
    if a > 0:
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); M = (E - e * np.sin(E)) % (2 * np.pi)
    else: M = np.nan
    return dict(a=a, e=e, i=np.degrees(i), node=np.degrees(Om), peri=np.degrees(w), M=np.degrees(M), q=a * (1 - e), r=rn)
