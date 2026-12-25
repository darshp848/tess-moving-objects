"""Reviewer's own orbit fit. Does not import three/code. Own equations of motion:
Sun + Mercury..Neptune (system barycentres) as point masses from DE440 (jplephem), particle integrated
in the barycentric ICRF with scipy DOP853, first-order relativity term of the Sun, light time by iteration,
topocentric observer from astropy EarthLocation. Astrometric place (no aberration), compared with Gaia-frame positions.
Usage: python orbit2.py DE440S.bsp positions.json out.json"""
import sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2d
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'
K = SPK.open(sys.argv[1])
AU = 149597870.7; C = 299792.458 * 86400 / AU
GM = {10: 132712440041.279419, 1: 22031.868551, 2: 324858.592, 3: 403503.235625, 4: 42828.375816, 5: 126712764.1, 6: 37940584.8418, 7: 5794556.4, 8: 6836527.10058}
GM = {k: v * 86400. ** 2 / AU ** 3 for k, v in GM.items()}
def body(k, jd): return K[0, k].compute(jd) / AU
def earth(jd): return (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU
def rhs(t, y, jd0):
    r = y[:3]; a = np.zeros(3)
    for k, g in GM.items():
        d = body(k, jd0 + t) - r; a += g * d / np.linalg.norm(d) ** 3
    s = r - body(10, jd0 + t); rs = np.linalg.norm(s); v = y[3:]   # Sun's relativity term (velocity taken as barycentric)
    a += GM[10] / (C * C * rs ** 3) * ((4 * GM[10] / rs - v @ v) * s + 4 * (s @ v) * v)
    return np.r_[v, a]
SITE = {'W84': EarthLocation.from_geodetic(-70.8065 * u.deg, -30.1690 * u.deg, 2207 * u.m), '309': EarthLocation.from_geodetic(-70.4028 * u.deg, -24.6254 * u.deg, 2635 * u.m),
        'X11': EarthLocation.from_geodetic(-70.4028 * u.deg, -24.6254 * u.deg, 2635 * u.m)}
def prep(pos):
    t = Time([p['utc_mid'].rstrip('Z') for p in pos], scale='utc'); jd = t.tdb.jd
    obs = []
    for p, ti, j in zip(pos, t, jd):
        g, _ = SITE.get(p.get('stn', 'W84'), SITE['W84']).get_gcrs_posvel(ti)
        obs.append(earth(j) + g.xyz.to_value(u.au))
    return jd, np.array(obs)
def predict(state, jd0, jd, obs):
    out = np.zeros((len(jd), 2)); dist = np.zeros(len(jd))
    lo, hi = min(jd.min(), jd0) - jd0 - 1, max(jd.max(), jd0) - jd0 + 1
    sols = []
    for end in (lo, hi):
        sols.append(solve_ivp(rhs, (0, end), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True, args=(jd0,)))
    for i, (j, o) in enumerate(zip(jd, obs)):
        lt = 0.
        for it in range(3):
            tt = j - jd0 - lt; r = (sols[0] if tt < 0 else sols[1]).sol(tt)[:3]; d = r - o; lt = np.linalg.norm(d) / C
        out[i] = np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / np.linalg.norm(d))); dist[i] = np.linalg.norm(d)
    return out, dist
def resid(state, jd0, jd, obs, ra, dec, era, edec):
    p, _ = predict(state, jd0, jd, obs)
    dra = ((ra - p[:, 0] + 180) % 360 - 180) * np.cos(np.radians(dec)) * 3600; dde = (dec - p[:, 1]) * 3600
    return np.r_[dra / era, dde / edec]
def fit(pos, state0, jd0):
    jd, obs = prep(pos)
    ra = np.array([p['ra_deg'] for p in pos]); dec = np.array([p['dec_deg'] for p in pos])
    era = np.array([p['rms_ra'] for p in pos]); edec = np.array([p['rms_dec'] for p in pos])
    r = least_squares(resid, state0, args=(jd0, jd, obs, ra, dec, era, edec), x_scale=[1, 1, 1, 1e-3, 1e-3, 1e-3], xtol=1e-14, ftol=1e-12)
    n = len(pos); z = r.fun
    cov = np.linalg.inv(r.jac.T @ r.jac)
    return dict(state=r.x, chi2=float(z @ z), dof=2 * n - 6, p=float(chi2d.sf(z @ z, 2 * n - 6)) if 2 * n > 6 else None, z_ra=z[:n], z_dec=z[n:], cov=cov, jd0=jd0, jac=r.jac)
def elements(state, jd0):
    s = body(10, jd0); vs = K[0, 10].compute_and_differentiate(jd0)[1] / AU
    r, v = state[:3] - s, state[3:] - vs
    eps = np.radians(23.439291111); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r, v = R @ r, R @ v; mu = GM[10]
    h = np.cross(r, v); ev = np.cross(v, h) / mu - r / np.linalg.norm(r); e = np.linalg.norm(ev)
    a = 1 / (2 / np.linalg.norm(r) - v @ v / mu); i = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    nd = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(nd[1], nd[0])) % 360
    peri = np.degrees(np.arctan2(np.cross(nd, ev) @ h / np.linalg.norm(h), nd @ ev)) % 360
    return dict(a=a, e=e, i=i, q=a * (1 - e), node=node, peri=peri, r=float(np.linalg.norm(r)))
