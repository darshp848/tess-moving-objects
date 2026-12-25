"""Session Q orbit code. Barycentric ICRF, au, day, JD TDB. Sun (with the inner planets) and four giant planets, RK4 of 4 d on a 1 d planet table.
fit(): Levenberg-Marquardt on six free numbers (tangent-plane place, motion, 1/distance, radial motion/distance)."""
import os, numpy as np
from numba import njit, prange
from pathlib import Path
from jplephem.spk import SPK
DL = Path(os.environ['Q_DL']); AU = 149597870.7; GM = 0.00029591220828411951; C = 173.144632674; AS = 180 / np.pi * 3600
MASS = np.array([1 + 1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708, 1 / 1047.3486, 1 / 3497.898, 1 / 22902.98, 1 / 19412.24]); H = 4; TG = 2446000.5
K = SPK.open(str(DL / 'jpl/de440s.bsp'))
K[0, 3].compute(2458000.5); K[3, 399].compute(2458000.5)          # read into memory now: child processes share the file handle and would mix up their reads
_f = DL / 'planets_q.npy'
if not _f.exists(): t = np.arange(TG, 2463000, 1.); np.save(_f, np.stack([K[0, i].compute(t).T for i in (10, 5, 6, 7, 8)], 1) / AU)
P = np.ascontiguousarray(np.load(_f))
_T = np.load(DL.parent / 'linker/work/linkcache/tess_geo.npy')
def earth(t): return ((K[0, 3].compute(t) + K[3, 399].compute(t)).T / AU)
def tess(t):
    t = np.asarray(t, float); i = np.clip(np.searchsorted(_T[:, 0], t) - 1, 0, len(_T) - 2); h = _T[i + 1, 0] - _T[i, 0]; q = ((t - _T[i, 0]) / h)[:, None]; h = h[:, None]; a, b = _T[i], _T[i + 1]
    return earth(t) + (1 + 2 * q) * (1 - q)**2 * a[:, 1:4] + q * (1 - q)**2 * h * a[:, 4:7] + q * q * (3 - 2 * q) * b[:, 1:4] + q * q * (q - 1) * h * b[:, 4:7]
_LS = [(2441317.5, 10), (2441499.5, 11), (2441683.5, 12), (2442048.5, 13), (2442413.5, 14), (2442778.5, 15), (2443144.5, 16), (2443509.5, 17), (2443874.5, 18), (2444239.5, 19), (2444786.5, 20), (2445151.5, 21), (2445516.5, 22), (2446247.5, 23), (2447161.5, 24), (2447892.5, 25), (2448257.5, 26), (2448804.5, 27), (2449169.5, 28), (2449534.5, 29), (2450083.5, 30), (2450630.5, 31), (2451179.5, 32), (2453736.5, 33), (2454832.5, 34), (2456109.5, 35), (2457204.5, 36), (2457754.5, 37)]
def utc2tdb(jd): jd = np.asarray(jd, float); return jd + (32.184 + np.array([x[1] for x in _LS])[np.searchsorted([x[0] for x in _LS], jd, side='right') - 1]) / 86400
_OBS = {}
def _codes():
    for l in open(DL / 'mpc/ObsCodes.html', encoding='latin1'):
        try: _OBS[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
        except ValueError: pass
_codes()                                                  # at import: threads must not meet a half-filled table
def ground(jd_utc, code):
    """Observer positions; None for a code without fixed coordinates."""
    if code not in _OBS: return None
    lon, c, s = _OBS[code]; jd = np.atleast_1d(np.asarray(jd_utc, float)); th = 2 * np.pi * (0.7790572732640 + 1.00273781191135448 * (jd - 2451545.0)) + np.radians(lon); R = 6378.137 / AU
    return earth(utc2tdb(jd)) + R * np.stack([c * np.cos(th), c * np.sin(th), np.full(len(jd), s)], 1)
def unit(ra, dec): ra, dec = np.radians(ra), np.radians(dec); return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)
def frame(u): e = np.array([-u[1], u[0], 0.]); e /= np.linalg.norm(e); return np.array([e, np.cross(u, e), u])

@njit(cache=True, error_model='numpy')
def _acc(x, k, P, M, a):
    a[:] = 0
    for j in range(M.size):
        d0, d1, d2 = P[k, j, 0] - x[0], P[k, j, 1] - x[1], P[k, j, 2] - x[2]; r2 = d0 * d0 + d1 * d1 + d2 * d2 + 1e-7; w = GM * M[j] / (r2 * np.sqrt(r2)); a[0] += w * d0; a[1] += w * d1; a[2] += w * d2

@njit(cache=True, error_model='numpy')
def prop(x0, v0, t0, ts, P, M):
    """States at the times ts; t0 lies on the 1 d grid."""
    n = ts.size; out = np.empty((n, 6)); a = np.empty(3); b = np.empty(3); c = np.empty(3); d = np.empty(3); k0 = int(round(t0 - TG)); o = np.argsort(ts); y = np.empty(3)
    for sgn in (1, -1):
        x = x0.copy(); v = v0.copy(); k = k0; s = 0.; h = float(H * sgn); m = 0 if sgn == 1 else n - 1
        while 0 <= m < n and (ts[o[m]] - TG - k0) * sgn < 0: m += sgn
        while 0 <= m < n:
            _acc(x, k, P, M, a); v2 = v + h / 2 * a; _acc(x + h / 2 * v, k + H // 2 * sgn, P, M, b); v3 = v + h / 2 * b; _acc(x + h / 2 * v2, k + H // 2 * sgn, P, M, c); v4 = v + h * c; _acc(x + h * v3, k + H * sgn, P, M, d)
            xn = x + h / 6 * (v + 2 * v2 + 2 * v3 + v4); vn = v + h / 6 * (a + 2 * b + 2 * c + d)
            while 0 <= m < n:
                u = (ts[o[m]] - TG - k0) * sgn
                if u >= s + H: break
                q = (u - s) / H; i = o[m]
                for j in range(3):
                    out[i, j] = (1 + 2 * q) * (1 - q)**2 * x[j] + q * (1 - q)**2 * h * v[j] + q * q * (3 - 2 * q) * xn[j] + q * q * (q - 1) * h * vn[j]; out[i, 3 + j] = v[j] + q * (vn[j] - v[j])
                m += sgn
            x = xn; v = vn; k += H * sgn; s += H
    return out

@njit(cache=True, error_model='numpy')
def look(X0, t0, ts, obs, P, M):
    """Vector from the observer to the object with light time; (n,3) in au."""
    n = ts.size; D = np.empty((n, 3)); lt = np.empty(n); r = np.sqrt((X0[0] - obs[0, 0])**2 + (X0[1] - obs[0, 1])**2 + (X0[2] - obs[0, 2])**2); te = ts - r / C; X = prop(X0[:3].copy(), X0[3:].copy(), t0, te, P, M)
    for i in range(n):
        dt = 0.
        for _ in range(3):
            for j in range(3): D[i, j] = X[i, j] + dt * X[i, 3 + j] - obs[i, j]
            dt = ts[i] - np.sqrt((D[i]**2).sum()) / C - te[i]
    return D

@njit(cache=True, error_model='numpy')
def tostate(p, F, o0):
    X = np.empty(6); r = 1 / p[4]
    for i in range(3): u = p[0] * F[0, i] + p[1] * F[1, i] + F[2, i]; X[i] = o0[i] + r * u; X[3 + i] = r * (p[2] * F[0, i] + p[3] * F[1, i]) + r * p[5] * u
    return X

@njit(cache=True, error_model='numpy')
def resid(p, F, o0, t0, ts, obs, E, N, U, w, P, M):
    """Weighted residuals E, N on each datum's own tangent plane."""
    D = look(tostate(p, F, o0), t0, ts, obs, P, M); n = ts.size; r = np.empty(2 * n)
    for i in range(n):
        z = max(D[i] @ U[i], 1e-3); g = np.sqrt((D[i]**2).sum()); z = max(z, .1 * g); r[2 * i] = (D[i] @ E[i]) / z * AS * w[i]; r[2 * i + 1] = (D[i] @ N[i]) / z * AS * w[i]
    return r

ST = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-6, 1e-8])
@njit(cache=True, error_model='numpy')
def lm(p, F, o0, t0, ts, obs, E, N, U, w, P, M, iters):
    """Returns p, chi2, converged."""
    lam = 1e-3; r = resid(p, F, o0, t0, ts, obs, E, N, U, w, P, M); c = r @ r; J = np.empty((r.size, 6)); conv = False; small = 0
    for it in range(iters):
        for k in range(6): q = p.copy(); q[k] += ST[k]; J[:, k] = (resid(q, F, o0, t0, ts, obs, E, N, U, w, P, M) - r) / ST[k]
        A = J.T @ J; g = J.T @ r; s = np.sqrt(np.diag(A)) + 1e-30; B = A / np.outer(s, s); acc = False
        for _ in range(12):
            L = B.copy()
            for k in range(6): L[k, k] += lam + 1e-13
            dp = -np.linalg.solve(L, g / s) / s; q = p + dp
            if 1 / 3000 < q[4] < 1 / .5 and abs(q[5]) < .1 and max(abs(q[2]), abs(q[3])) < .2 and max(abs(q[0]), abs(q[1])) < 1.:
                rq = resid(q, F, o0, t0, ts, obs, E, N, U, w, P, M); cq = rq @ rq
                if np.isfinite(cq) and cq < c + 1e-9:
                    d = c - cq; p, r, c = q, rq, cq; lam = max(lam / 10, 1e-12); acc = True; break
            lam *= 7
        if not acc: conv = lam > 1e3 and np.abs(g / s).max() < 1e-2 * (1 + np.sqrt(c)); break
        if d < 1e-3: small += 1
        else: small = 0
        if small >= 2: conv = True; break
    return p, c, conv

class Set:
    """Data: t (JD TDB), obs, unit vectors, sigma (arcsec)."""
    def __init__(s, t, obs, u, sig): s.t, s.obs, s.u, s.sig = map(np.asarray, (t, obs, u, sig)); e = np.stack([-s.u[:, 1], s.u[:, 0], 0 * s.u[:, 0]], 1); s.E = e / np.linalg.norm(e, axis=1)[:, None]; s.N = np.cross(s.u, s.E)
    def __add__(a, b): return Set(np.r_[a.t, b.t], np.r_[a.obs, b.obs], np.r_[a.u, b.u], np.r_[a.sig, b.sig])
    def pick(s, m): return Set(s.t[m], s.obs[m], s.u[m], s.sig[m])
    def args(s): return s.t, s.obs, s.E, s.N, s.u, 1 / s.sig, P, MASS
class Frame:
    def __init__(s, S): i = np.argmin(abs(S.t - np.median(S.t))); s.t0 = float(np.round(S.t[i] - TG) + TG); s.o0 = earth(np.array([s.t0]))[0]; s.F = frame(S.u[i])
    def par(s, X, t):
        """State X at time t (grid day) -> parameters at t0."""
        X, t1 = togrid(X, t); Y = prop(X[:3].copy(), X[3:].copy(), t1, np.array([s.t0]), P, MASS)[0] if t1 != s.t0 else X; d = Y[:3] - s.o0; z = d @ s.F[2]; g = 1 / z; a, b = d @ s.F[0] * g, d @ s.F[1] * g; vz = Y[3:] @ s.F[2] * g; return np.array([a, b, Y[3:] @ s.F[0] * g - vz * a, Y[3:] @ s.F[1] * g - vz * b, g, vz])
def fit(S, starts, fr, iters=60):
    best = None
    for p in starts:
        if not np.isfinite(p).all() or p[4] <= 0: continue
        r = lm(np.array(p, float), fr.F, fr.o0, fr.t0, *S.args(), iters)
        if np.isfinite(r[1]) and (best is None or r[1] < best[1] - 1e-6 or (r[2] and not best[2] and r[1] < best[1] + 1e-2)): best = r
    return best
def off(p, S, fr): return resid(p, fr.F, fr.o0, fr.t0, S.t, S.obs, S.E, S.N, S.u, np.ones(len(S.t)), P, MASS).reshape(-1, 2)
def ranging(S, fr, R=(6, 9, 14, 20, 28, 36, 44, 55, 80, 130)):
    """Starts from the positions alone: for each distance the best linear place and motion, no radial motion."""
    out = []; M = np.stack([np.ones(len(S.t)), S.t - fr.t0], 1); W = 1 / S.sig[:, None]
    for d in R:
        p = np.array([0, 0, 0, 0, 1 / d, 0.])
        for _ in range(4): k = np.linalg.lstsq(M * W, -off(p, S, fr) / AS * W, rcond=None)[0]; p[:2] += k[0]; p[2:4] += k[1]
        out.append(p)
    return out
def elements(X, t):
    k = int(round(t - TG)); x = X[:3] - P[k, 0]; v = X[3:] - (P[k + 1, 0] - P[k - 1, 0]) / 2; r = np.linalg.norm(x); mu = GM; e_ = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(e_), np.sin(e_)], [0, -np.sin(e_), np.cos(e_)]]); x, v = R @ x, R @ v
    h = np.cross(x, v); a = 1 / (2 / r - v @ v / mu); ev = np.cross(v, h) / mu - x / r; e = np.linalg.norm(ev); return dict(a=a, e=e, i=np.degrees(np.arccos(h[2] / np.linalg.norm(h))), node=np.degrees(np.arctan2(h[0], -h[1])) % 360, q=h @ h / mu / (1 + e), r=r)

def togrid(X, t):
    """State at time t -> state at the nearest day of the planet table, with the pull of the Sun and planets (half kick, drift, half kick). The old shortcut left the velocity unchanged: up to 140 arcsec off after 7 years."""
    X = np.asarray(X, float); t1 = float(np.round(t - TG) + TG); h = t1 - t
    def acc(x, u): k = u - TG; i = int(np.floor(k)); d = P[i] * (1 - k + i) + P[i + 1] * (k - i) - x; return (GM * MASS[:, None] * d / (np.linalg.norm(d, axis=1)**3)[:, None]).sum(0)
    v = X[3:] + h / 2 * acc(X[:3], t); x = X[:3] + h * v; return np.r_[x, v + h / 2 * acc(x, t1)], t1
