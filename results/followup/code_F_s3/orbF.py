"""Orbit fit and prediction for the S3 1-3 slow follow-up (session F subagent).

State vector (barycentric ICRF, au, au/day) at JD TDB T0, moved with the Sun (inner planets added) and the four giant
planets (JPL DE440s, 1 d grid, RK4 with 2 d steps, Hermite interpolation between steps). Observer: TESS (JPL Horizons
vectors, 2 h) or a ground site (astropy), with light time. Positions are astrometric ICRF.
"""
import json, os, urllib.parse, urllib.request, time, warnings
from pathlib import Path
import numpy as np
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'ignore'
warnings.filterwarnings('ignore')
W = Path(os.environ.get('S3WORK', '/home/user/s3work'))
BSP = Path(os.environ.get('DE440S', '/home/user/wt-s3/work/linkcache/de440s.bsp'))
AU = 149597870.7; GM = 0.00029591220828411951; C = 173.144632674; AS = 180 / np.pi * 3600
MASS = np.array([1 + 1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708, 1 / 1047.3486, 1 / 3497.898, 1 / 22902.98, 1 / 19412.24])
T0 = 2458396.5; G0, G1 = 2456000.5, 2461800.5
SITE = dict(ztf=(-116.863, 33.356, 1712), decam=(-70.8065, -30.1690, 2207), cfht=(-155.4689, 19.8253, 4204), ps1=(-156.2571, 20.7083, 3052))
_k = None
def spk():
    global _k
    if _k is None:
        from jplephem.spk import SPK
        _k = SPK.open(str(BSP))
    return _k
def grid():
    f = W / 'planets_F.npy'
    if not f.exists():
        t = np.arange(G0, G1 + .1, 1.0); k = spk()
        np.save(f, np.stack([k[0, i].compute(t).T for i in (10, 5, 6, 7, 8)], 1) / AU)
    return np.load(f)
PG = None
def acc(x, k):
    a = np.zeros_like(x)
    for j in range(5):
        d = PG[k, j] - x; r2 = (d * d).sum(-1)
        a += (GM * MASS[j] / (r2 * np.sqrt(r2)))[..., None] * d
    return a
def propagate(s, tmin, tmax, H=2):
    """s: (N,6) states at T0. Returns node times and states (nodes, N, 6) covering tmin..tmax."""
    global PG
    if PG is None: PG = grid()
    s = np.atleast_2d(s); k0 = int(round(T0 - G0)); out = {0: s.copy()}
    for sg, far in ((1, tmax - T0), (-1, T0 - tmin)):
        x, v, k = s[:, :3].copy(), s[:, 3:].copy(), k0; h = float(H * sg); n = 0
        while n * H < far + H:
            a1 = acc(x, k); a2 = acc(x + .5 * h * v + .125 * h * h * a1, k + sg * H // 2); a3 = acc(x + h * v + .5 * h * h * a2, k + sg * H)
            x = x + h * v + h * h * (a1 + 2 * a2) / 6; v = v + h * (a1 + 4 * a2 + a3) / 6; k += sg * H; n += 1
            out[sg * n] = np.concatenate([x, v], 1)
    i = np.array(sorted(out)); return T0 + i * H, np.stack([out[j] for j in i])
def interp(tn, S, t):
    """States at times t (M,) -> positions (M, N, 3), by Hermite interpolation."""
    t = np.atleast_1d(t); i = np.clip(np.searchsorted(tn, t, side='right') - 1, 0, len(tn) - 2); h = tn[1] - tn[0]; q = ((t - tn[i]) / h)[:, None, None]
    x0, v0, x1, v1 = S[i, :, :3], S[i, :, 3:], S[i + 1, :, :3], S[i + 1, :, 3:]
    return (1 + 2 * q) * (1 - q)**2 * x0 + q * (1 - q)**2 * h * v0 + q * q * (3 - 2 * q) * x1 + q * q * (q - 1) * h * v1
def interp1(tn, S, t):
    """As interp but t has shape (M, N): a different time for each orbit (light time)."""
    i = np.clip(np.searchsorted(tn, t.ravel(), side='right').reshape(t.shape) - 1, 0, len(tn) - 2); h = tn[1] - tn[0]; q = ((t - tn[i]) / h)[..., None]; n = np.arange(S.shape[1])[None, :]
    x0, v0, x1, v1 = S[i, n, :3], S[i, n, 3:], S[i + 1, n, :3], S[i + 1, n, 3:]
    return (1 + 2 * q) * (1 - q)**2 * x0 + q * (1 - q)**2 * h * v0 + q * q * (3 - 2 * q) * x1 + q * q * (q - 1) * h * v1
def earth(jd):
    k = spk(); return ((k[0, 3].compute(jd) + k[3, 399].compute(jd)) / AU).T
def sun(jd): return (spk()[0, 10].compute(jd) / AU).T
_tess = None
def tess_geo():
    global _tess
    f = W / 'tess_geo_F.npy'
    if _tess is None:
        if not f.exists():
            out = []
            for a, b in ((2458375.5, 2458416.5), (2459108.5, 2459150.5)):
                q = dict(format='json', COMMAND="'-95'", OBJ_DATA='NO', MAKE_EPHEM='YES', CSV_FORMAT='YES', EPHEM_TYPE='VECTORS', CENTER="'500@399'", START_TIME=f"'JD{a}'", STOP_TIME=f"'JD{b}'", STEP_SIZE="'2h'", VEC_TABLE="'2'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")
                req = urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'research-client/1.0'})
                r = json.load(urllib.request.urlopen(req, timeout=90))['result']; rows = r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')
                out += [[float(x.split(',')[0])] + [float(v) for v in x.split(',')[2:8]] for x in rows]
            np.save(f, np.array(out))
        _tess = np.load(f)
    return _tess
def obs_tess(jd):
    T = tess_geo(); jd = np.atleast_1d(jd); i = np.clip(np.searchsorted(T[:, 0], jd, side='right') - 1, 0, len(T) - 2)
    if (np.abs(T[i, 0] - jd) > .2).any(): raise ValueError('time outside the TESS table')
    h = (T[i + 1, 0] - T[i, 0])[:, None]; q = ((jd - T[i, 0]))[:, None] / h; x0, v0, x1, v1 = T[i, 1:4], T[i, 4:7], T[i + 1, 1:4], T[i + 1, 4:7]
    return earth(jd) + (1 + 2 * q) * (1 - q)**2 * x0 + q * (1 - q)**2 * h * v0 + q * q * (3 - 2 * q) * x1 + q * q * (q - 1) * h * v1
def obs_site(mjd_utc, site):
    """Returns JD TDB and observer position. site None = geocentre."""
    t = Time(np.atleast_1d(mjd_utc), format='mjd', scale='utc'); jd = t.tdb.jd; p = earth(jd)
    if site:
        s = SITE[site]; p = p + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    return jd, p
def sky(tn, S, jd, ob):
    """RA, Dec (deg) arrays (M, N) for observer positions ob (M,3) at JD TDB jd (M,), with light time."""
    jd = np.atleast_1d(jd); x = interp(tn, S, jd); d = x - ob[:, None, :]
    for _ in range(2):
        lt = np.linalg.norm(d, axis=-1) / C; d = interp1(tn, S, jd[:, None] - lt) - ob[:, None, :]
    r = np.linalg.norm(d, axis=-1); return np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360, np.degrees(np.arcsin(d[..., 2] / r)), r
EPS = np.radians(23.4392911)
def elements(s, jd=T0):
    """Heliocentric osculating elements (J2000 ecliptic) for states (N,6) at jd."""
    s = np.atleast_2d(s); k = spk(); p, v = k[0, 10].compute_and_differentiate(jd); x = s[:, :3] - p / AU; w = s[:, 3:] - v / AU
    R = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]]); x = x @ R.T; w = w @ R.T
    r = np.linalg.norm(x, axis=1); v2 = (w * w).sum(1); a = 1 / (2 / r - v2 / GM); hv = np.cross(x, w); h = np.linalg.norm(hv, axis=1); ev = np.cross(w, hv) / GM - x / r[:, None]; e = np.linalg.norm(ev, axis=1)
    i = np.degrees(np.arccos(hv[:, 2] / h)); node = np.degrees(np.arctan2(hv[:, 0], -hv[:, 1])) % 360; nv = np.c_[np.cos(np.radians(node)), np.sin(np.radians(node)), 0 * node]
    peri = np.degrees(np.arctan2((np.cross(nv, ev) * hv).sum(1) / h, (nv * ev).sum(1))) % 360
    f = np.arctan2((np.cross(ev, x) * hv).sum(1) / h, (ev * x).sum(1)); E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(f / 2)); M = np.degrees(E - e * np.sin(E)) % 360
    return dict(a=a, e=e, i=i, q=a * (1 - e), node=node, peri=peri, M=M, r=r)

class Fit:
    """Observations: TESS lines (as tools/c tracks) and ground points (mjd_utc mid, ra, dec, sigma arcsec, site)."""
    def __init__(self, lines=(), points=()):
        self.lines = list(lines); self.points = list(points); self.lt = []
        for L in self.lines:
            t = np.linspace(L['start'], L['stop'], 9); self.lt.append((t, obs_tess(t)))
        if self.points:
            self.pjd, self.pob = [np.concatenate(v) for v in zip(*[obs_site(p[0], p[4]) for p in self.points])]
        ts = [L['start'] for L in self.lines] + [L['stop'] for L in self.lines] + (list(self.pjd) if self.points else [])
        self.tmin, self.tmax = min(ts + [T0]) - 3, max(ts + [T0]) + 3
    def resid(self, s):
        tn, S = propagate(s, self.tmin, self.tmax); out = []
        for L, (t, ob) in zip(self.lines, self.lt):
            ra, de, _ = sky(tn, S, t, ob); c = np.cos(np.radians(L['dec'])); E = ((ra - L['ra'] + 180) % 360 - 180) * c * 3600; N = (de - L['dec']) * 3600; tm = t - t.mean()
            for y, rate in ((E, L['rate_ra']), (N, L['rate_dec'])):
                b = (tm[:, None] * y).sum(0) / (tm**2).sum(); out += [y.mean(0) / L['sigma_pos'], (b - rate) / L['sigma_rate']]
        if self.points:
            ra, de, _ = sky(tn, S, self.pjd, self.pob)
            for j, p in enumerate(self.points):
                out += [((ra[j] - p[1] + 180) % 360 - 180) * np.cos(np.radians(p[2])) * 3600 / p[3], (de[j] - p[2]) * 3600 / p[3]]
        return np.array(out).T        # (N, nres)
    def solve(self, s0=None):
        from scipy.optimize import least_squares
        sc = np.array([1e-2, 1e-2, 1e-2, 1e-5, 1e-5, 1e-5]); best = None
        def f(p): return self.resid((p * sc)[None])[0]
        def jac(p):
            d = 1e-4; P = np.r_[[p], p + d * np.eye(6), p - d * np.eye(6)] * sc; R = self.resid(P); return ((R[1:7] - R[7:]) / (2 * d)).T
        starts = [s0] if s0 is not None else [self.guess(r, rd) for r in (22, 30, 31, 40, 55) for rd in (-.3, 0, .3)]
        for g in starts:
            try: q = least_squares(f, g / sc, jac=jac, x_scale='jac', max_nfev=200)
            except Exception: continue
            if best is None or q.cost < best.cost: best = q
        J = best.jac; cov = np.linalg.pinv(J.T @ J) * np.outer(sc, sc); self.s = best.x * sc; self.cov = cov; self.chi2 = 2 * best.cost; self.nres = len(best.fun); return self.s, cov, self.chi2
    def guess(self, r, rd):
        """Start: distance r from the observer along the first line of sight, radial speed rd (in units of escape), sky motion from the line."""
        if self.lines:
            L = self.lines[0]; t = .5 * (L['start'] + L['stop']); ob = obs_tess(np.array([t - .5, t + .5])); ra, de = L['ra'], L['dec']; ra_r, de_r = L['rate_ra'], L['rate_dec']
        else: raise ValueError('needs a line')
        def unit(a, d): a, d = np.radians(a), np.radians(d); return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
        u0 = unit(ra - .5 * ra_r / 3600 / np.cos(np.radians(de)), de - .5 * de_r / 3600); u1 = unit(ra + .5 * ra_r / 3600 / np.cos(np.radians(de)), de + .5 * de_r / 3600)
        vr = rd * np.sqrt(2 * GM / r); x0 = ob[0] + (r - .5 * vr) * u0; x1 = ob[1] + (r + .5 * vr) * u1; v = x1 - x0; x = .5 * (x0 + x1)
        # move to T0 with a two-body step (short)
        dt = T0 - t; a = -GM * x / np.linalg.norm(x)**3; return np.r_[x + v * dt + .5 * a * dt * dt, v + a * dt]
def draw(s, cov, n, seed=0):
    return np.random.default_rng(seed).multivariate_normal(s, cov, n, method='svd')
def predict(s, cov, mjd_utc, site, n=1500, seed=0):
    """Nominal place and covariance (arcsec^2, E N) for each time."""
    P = np.r_[[s], draw(s, cov, n, seed)]; jd, ob = obs_site(mjd_utc, site); tn, S = propagate(P, min(jd.min(), T0) - 3, max(jd.max(), T0) + 3); ra, de, r = sky(tn, S, jd, ob); out = []
    for j in range(len(jd)):
        c = np.cos(np.radians(de[j, 0])); E = ((ra[j, 1:] - ra[j, 0] + 180) % 360 - 180) * c * 3600; N = (de[j, 1:] - de[j, 0]) * 3600; out.append((ra[j, 0], de[j, 0], np.cov(np.array([E, N])), r[j, 0]))
    return out
