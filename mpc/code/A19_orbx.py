"""Reviewer's own orbit code. Barycentric N-body test particle (Sun + 8 planets + Pluto as point masses, DE440s),
fixed-step RK4 (4 d) with Hermite interpolation, light time, topocentric observers. Nothing imported from the repository."""
import numpy as np, json, os, urllib.request, urllib.parse
from jplephem.spk import SPK
from astropy.time import Time
from astropy.utils import iers; iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'
import warnings; warnings.filterwarnings('ignore')
K = SPK.open('/tmp/claude-0/-home-user-tess-moving-objects/eb3d66f4-f3df-5eb1-803c-7004fc967ec0/scratchpad/k/de440s.bsp'); AU = 149597870.7; C = 173.14463267424
GMS = 2.9591220828411956e-04
GM = {10: GMS, 1: 4.9125001948893182e-11, 2: 7.2434523326441187e-10, 3: 8.9970113929473466e-10, 4: 9.5495488297258119e-11, 5: 2.8253458252257917e-07, 6: 8.4597059933762903e-08, 7: 1.2920265649682399e-08, 8: 1.5243573478851939e-08, 9: 2.1750964648933581e-12}
OBL = np.radians(23.439291111); H = 4.0
def body(b, jd): return K[0, b].compute(jd) / AU
def earth(jd): return (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU
def acc(x, P):
    a = np.zeros_like(x)
    for b, p in P.items():
        d = p - x; a += GM[b] * d / (np.linalg.norm(d, axis=-1, keepdims=True)**3)
    return a
class Traj:
    """states (N,6) at epoch jd0 (TDB), integrated over [lo, hi]."""
    def __init__(s, X0, jd0, lo, hi):
        X0 = np.atleast_2d(X0); s.jd0 = jd0; nf = int(np.ceil((hi - jd0) / H)) + 2; nb = int(np.ceil((jd0 - lo) / H)) + 2
        s.t = jd0 + H * np.arange(-nb, nf + 1); S = np.zeros((len(s.t),) + X0.shape); S[nb] = X0
        for sgn, n in ((1, nf), (-1, nb)):
            h = sgn * H; tt = jd0 + h * 0.5 * np.arange(0, 2 * n + 1); PP = {b: body(b, tt).T for b in GM}; x = X0[:, :3].copy(); v = X0[:, 3:].copy()
            for k in range(n):
                P0 = {b: PP[b][2 * k] for b in GM}; P1 = {b: PP[b][2 * k + 1] for b in GM}; P2 = {b: PP[b][2 * k + 2] for b in GM}
                k1v = acc(x, P0); k1x = v
                k2v = acc(x + h / 2 * k1x, P1); k2x = v + h / 2 * k1v
                k3v = acc(x + h / 2 * k2x, P1); k3x = v + h / 2 * k2v
                k4v = acc(x + h * k3x, P2); k4x = v + h * k3v
                x = x + h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x); v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
                S[nb + sgn * (k + 1)] = np.c_[x, v]
        s.S = S
    def pos(s, jd):
        """positions (len(jd), N, 3), cubic Hermite"""
        jd = np.atleast_1d(jd); i = np.clip(((jd - s.t[0]) // H).astype(int), 0, len(s.t) - 2); u = ((jd - s.t[i]) / H)[:, None, None]
        p0, p1 = s.S[i, :, :3], s.S[i + 1, :, :3]; m0, m1 = s.S[i, :, 3:] * H, s.S[i + 1, :, 3:] * H
        return (2 * u**3 - 3 * u**2 + 1) * p0 + (u**3 - 2 * u**2 + u) * m0 + (-2 * u**3 + 3 * u**2) * p1 + (u**3 - u**2) * m1
    def sky(s, jd, obs):
        """astrometric RA, Dec in deg (len(jd), N) seen from obs (len(jd),3) barycentric au at jd TDB"""
        jd = np.atleast_1d(jd); lt = np.zeros((len(jd), s.S.shape[1]))
        for _ in range(3):
            d = np.stack([s.pos(jd - lt[:, j])[:, j] for j in range(s.S.shape[1])], 1) - obs[:, None, :]; r = np.linalg.norm(d, axis=-1); lt = r / C
        return np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360, np.degrees(np.arcsin(d[..., 2] / r)), r
def site_ctio(mjd_utc):
    """barycentric position (au) of DECam (CTIO 807) and TDB JD at UTC MJDs"""
    from astropy.coordinates import EarthLocation
    import astropy.units as u
    t = Time(np.atleast_1d(mjd_utc), format='mjd', scale='utc'); loc = EarthLocation.from_geodetic(-70.80653 * u.deg, -30.16606 * u.deg, 2215 * u.m)
    p, _ = loc.get_gcrs_posvel(t); jd = t.tdb.jd; return earth(jd).T + p.xyz.to_value(u.au).T, jd
def site_obs(mjd_utc, lon, lat, h):
    from astropy.coordinates import EarthLocation
    import astropy.units as u
    t = Time(np.atleast_1d(mjd_utc), format='mjd', scale='utc'); loc = EarthLocation.from_geodetic(lon * u.deg, lat * u.deg, h * u.m)
    p, _ = loc.get_gcrs_posvel(t); jd = t.tdb.jd; return earth(jd).T + p.xyz.to_value(u.au).T, jd
def geo(mjd_utc):
    t = Time(np.atleast_1d(mjd_utc), format='mjd', scale='utc'); jd = t.tdb.jd; return earth(jd).T, jd
def tess(jd_tdb, cache='/tmp/claude-0/-home-user-tess-moving-objects/eb3d66f4-f3df-5eb1-803c-7004fc967ec0/scratchpad/tess_hz.json'):
    """TESS barycentric position (au, ICRF) from JPL Horizons at TDB JDs (cached)."""
    jd_tdb = np.atleast_1d(jd_tdb); c = json.load(open(cache)) if os.path.exists(cache) else {}; out = []
    need = [j for j in jd_tdb if f'{j:.6f}' not in c]
    for i in range(0, len(need), 30):
        tl = ','.join(f"'{j:.6f}'" for j in need[i:i + 30])
        q = dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", TLIST=tl, TLIST_TYPE="'JD'", TIME_TYPE="'TDB'", VEC_TABLE="'1'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", CSV_FORMAT="'YES'")
        rq = urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'astro-review-client'})
        import time as _t
        for a in range(5):
            try: s = urllib.request.urlopen(rq, timeout=60).read().decode(); break
            except Exception as e:
                if a == 4: raise
                _t.sleep(3 * (a + 1))
        s = s[s.index('$$SOE') + 5:s.index('$$EOE')]
        for ln in s.strip().splitlines():
            f = ln.split(','); c[f'{float(f[0]):.6f}'] = [float(f[2]), float(f[3]), float(f[4])]
        json.dump(c, open(cache, 'w'))
    return np.array([c[f'{j:.6f}'] for j in jd_tdb])
def elements(X, jd):
    """heliocentric ecliptic J2000 osculating elements of barycentric state X at jd"""
    s = K[0, 10].compute_and_differentiate(jd); x = X[:3] - s[0] / AU; v = X[3:] - s[1] / AU
    R = np.array([[1, 0, 0], [0, np.cos(OBL), np.sin(OBL)], [0, -np.sin(OBL), np.cos(OBL)]]); x = R @ x; v = R @ v
    r = np.linalg.norm(x); h = np.cross(x, v); ev = np.cross(v, h) / GMS - x / r; e = np.linalg.norm(ev); a = 1 / (2 / r - v @ v / GMS)
    i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); n = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    w = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1))); w = 360 - w if ev[2] < 0 else w
    nu = np.arccos(np.clip(ev @ x / e / r, -1, 1)); nu = 2 * np.pi - nu if x @ v < 0 else nu
    M = np.nan
    if e < 1: E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); M = np.degrees(E - e * np.sin(E)) % 360
    return dict(a=a, e=e, i=i, q=a * (1 - e), node=node, peri=w, M=M, r=r)
class Fit:
    """obs: list of (jd_tdb, obs_pos(3), ra, dec, sigma_arcsec). Least squares on barycentric state at jd0."""
    def __init__(s, obs, jd0):
        s.jd = np.array([o[0] for o in obs]); s.O = np.array([o[1] for o in obs]); s.ra = np.array([o[2] for o in obs]); s.de = np.array([o[3] for o in obs]); s.sg = np.array([o[4] for o in obs]); s.jd0 = jd0
        s.lo = min(s.jd.min(), jd0) - 60; s.hi = max(s.jd.max(), jd0) + 60
    def res(s, XX):
        T = Traj(XX, s.jd0, s.lo, s.hi); ra, de, r = T.sky(s.jd, s.O); dx = ((ra - s.ra[:, None] + 180) % 360 - 180) * np.cos(np.radians(s.de))[:, None] * 3600; dy = (de - s.de[:, None]) * 3600
        return np.concatenate([dx / s.sg[:, None], dy / s.sg[:, None]], 0).T, dx.T, dy.T
    def start(s, dist, i0=None, k=4):
        """state at distance dist (au) along the line of sight of the observation nearest jd0, velocity from circular guess; refined by solve"""
        j = np.argmin(abs(s.jd - s.jd0)); u = np.array([np.cos(np.radians(s.de[j])) * np.cos(np.radians(s.ra[j])), np.cos(np.radians(s.de[j])) * np.sin(np.radians(s.ra[j])), np.sin(np.radians(s.de[j]))])
        x = s.O[j] + dist * u; sun = body(10, s.jd0); rr = x - sun; pole = np.array([0, -np.sin(OBL), np.cos(OBL)]); t = np.cross(pole, rr); t /= np.linalg.norm(t); v = t * np.sqrt(GMS / np.linalg.norm(rr)) + K[0, 10].compute_and_differentiate(s.jd0)[1] / AU
        return np.r_[x, v]
    def solve(s, X, it=25, bound=True, verbose=False):
        lam = 1e-3; r0 = s.res(X)[0][0]; c0 = r0 @ r0; sc = np.array([1e-4] * 3 + [1e-7] * 3)
        for n in range(it):
            XX = np.vstack([X] + [X + sc[k] * np.eye(6)[k] for k in range(6)]); R = s.res(XX)[0]; J = ((R[1:] - R[0]) / sc[:, None]).T; g = J.T @ R[0]; A = J.T @ J
            for _ in range(8):
                try: d = -np.linalg.solve(A + lam * np.diag(np.diag(A)), g)
                except Exception: lam *= 10; continue
                r1 = s.res(X + d)[0][0]; c1 = r1 @ r1
                if c1 < c0: X = X + d; dc = c0 - c1; c0 = c1; lam = max(lam / 5, 1e-9); break
                lam *= 10; dc = 0
            if verbose: print(n, c0, lam)
            if dc < 1e-6 and n > 3: break
        s.X = X; s.chi2 = c0; XX = np.vstack([X] + [X + sc[k] * np.eye(6)[k] for k in range(6)]); R = s.res(XX)[0]; s.J = ((R[1:] - R[0]) / sc[:, None]).T
        try: s.cov = np.linalg.inv(s.J.T @ s.J)
        except Exception: s.cov = np.linalg.pinv(s.J.T @ s.J)
        return X, c0
    def best(s, dists=(25, 32, 40, 50, 65), **kw):
        out = []
        for d in dists:
            try: X, c = s.solve(s.start(d), **kw); out.append((c, d, X, s.cov))
            except Exception as e: print('start', d, 'failed', str(e)[:80])
        out.sort(key=lambda o: o[0]); s.X, s.chi2, s.cov = out[0][2], out[0][0], out[0][3]; s.tries = [(round(o[0], 2), o[1]) for o in out]; return s.X, s.chi2
    def predict(s, jd, obs, n=400, seed=1):
        """place and 1-sigma error ellipse (arcsec, E N) at jd from obs positions; linearised samples of the covariance"""
        rng = np.random.default_rng(seed); XX = np.vstack([s.X, rng.multivariate_normal(s.X, s.cov, n)]); T = Traj(XX, s.jd0, min(s.lo, np.min(jd) - 30), max(s.hi, np.max(jd) + 30)); ra, de, r = T.sky(np.atleast_1d(jd), np.atleast_2d(obs)); out = []
        for k in range(len(ra)):
            dx = ((ra[k, 1:] - ra[k, 0] + 180) % 360 - 180) * np.cos(np.radians(de[k, 0])) * 3600; dy = (de[k, 1:] - de[k, 0]) * 3600; V = np.cov(np.array([dx, dy])); w, U = np.linalg.eigh(V)
            out.append(dict(ra=float(ra[k, 0]), dec=float(de[k, 0]), r=float(r[k, 0]), cov=V.tolist(), major=float(np.sqrt(w[1])), minor=float(np.sqrt(w[0])), pa=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180)))
        return out
def tess_obs(track, sig=12.):
    """track dict (btjd barycentric, ra, dec) -> obs rows seen from TESS"""
    t = np.array(track['btjd']) + 2457000.; P = tess(t); ra = np.radians(track['ra']); de = np.radians(track['dec'])
    u = np.c_[np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]; ts = t - (P * u).sum(1) / C; P2 = tess(ts)
    return [(ts[k], P2[k], track['ra'][k], track['dec'][k], sig) for k in range(len(t))]
def decam_obs(rows):
    out = []
    for m, ra, de, sg, *_ in rows:
        p, jd = site_ctio(m); out.append((jd[0], p[0], ra, de, sg))
    return out
def track(name, x):
    d = json.load(open('/tmp/claude-0/-home-user-tess-moving-objects/eb3d66f4-f3df-5eb1-803c-7004fc967ec0/scratchpad/r/' + name + '_known.json')); return min(d['fwd'], key=lambda h: abs(h['x'] - x))['track']
