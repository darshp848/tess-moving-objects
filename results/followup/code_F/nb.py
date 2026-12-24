"""Session F: small n-body tool. Barycentric test particle with Sun and planets (DE440s), astrometric places with light time.
Units au, day; equatorial ICRS; times are MJD (TDB for dynamics; UTC inputs are converted by the caller)."""
import math, os, numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
K2 = 0.01720209895 ** 2; C = 173.1446327; AU = 149597870.7
BSP = os.environ.get('DE440S', '/home/user/tess-moving-objects/work/linkcache/de440s.bsp')
_k = SPK.open(BSP)
BOD = [(10, 1.0), (1, 1 / 6023600.), (2, 1 / 408523.71), (3, 1 / 328900.56), (4, 1 / 3098708.), (5, 1 / 1047.3486), (6, 1 / 3497.898), (7, 1 / 22902.98), (8, 1 / 19412.24)]
EPS = math.radians(84381.448 / 3600); ROT = np.array([[1, 0, 0], [0, math.cos(EPS), math.sin(EPS)], [0, -math.sin(EPS), math.cos(EPS)]])

def body(b, mjd):
    """Barycentric position (au) of body b at MJD TDB (scalar or array) -> (..., 3)"""
    return np.moveaxis(np.asarray(_k[0, b].compute(np.asarray(mjd) + 2400000.5)) / AU, 0, -1)
def bodyv(b, mjd):
    p, v = _k[0, b].compute_and_differentiate(np.asarray(mjd) + 2400000.5); return np.moveaxis(np.asarray(p) / AU, 0, -1), np.moveaxis(np.asarray(v) / AU, 0, -1)
def earth(mjd):
    return body(3, mjd) + np.moveaxis(np.asarray(_k[3, 399].compute(np.asarray(mjd) + 2400000.5)) / AU, 0, -1)
def acc(t, y):
    r = y[:3]; a = np.zeros(3)
    for b, m in BOD:
        d = r - body(b, t); a -= K2 * m * d / np.linalg.norm(d) ** 3
    return np.r_[y[3:], a]
def integrate(X, V, t0, ts, rtol=1e-11):
    """Barycentric state at t0 -> dense solution callable over [min, max] of ts. Returns function f(t)->(n,3)."""
    lo, hi = min(t0, np.min(ts)) - 30, max(t0, np.max(ts)) + 30; y0 = np.r_[X, V]
    fw = solve_ivp(acc, (t0, hi), y0, method='DOP853', rtol=rtol, atol=1e-13, dense_output=True)
    bw = solve_ivp(acc, (t0, lo), y0, method='DOP853', rtol=rtol, atol=1e-13, dense_output=True)
    def f(t):
        t = np.atleast_1d(np.asarray(t, float)); o = np.empty((len(t), 3)); m = t >= t0
        if m.any(): o[m] = fw.sol(t[m])[:3].T
        if (~m).any(): o[~m] = bw.sol(t[~m])[:3].T
        return o
    return f
def observe(f, t, ob):
    """Astrometric RA, Dec (deg), distance. t MJD TDB (n,), ob barycentric observer (n,3)."""
    lt = np.zeros(len(t))
    for _ in range(3): d = f(t - lt) - ob; D = np.linalg.norm(d, axis=1); lt = D / C
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / D)), D
def elements(X, V, mu=K2):
    """Equatorial state (helio- or barycentric as given) -> ecliptic elements, degrees."""
    r, v = ROT @ X, ROT @ V; h = np.cross(r, v); R = np.linalg.norm(r); a = 1 / (2 / R - v @ v / mu); ev = np.cross(v, h) / mu - r / R; e = np.linalg.norm(ev)
    i = math.acos(h[2] / np.linalg.norm(h)); n = np.array([-h[1], h[0], 0.]); node = math.atan2(n[1], n[0]) % (2 * math.pi)
    peri = math.atan2(np.cross(n, ev) @ h / np.linalg.norm(h), n @ ev) % (2 * math.pi); E = math.atan2(r @ v / math.sqrt(mu * abs(a)), 1 - R / a); M = (E - e * math.sin(E)) % (2 * math.pi)
    return dict(a=a, e=e, i=math.degrees(i), node=math.degrees(node), peri=math.degrees(peri), M=math.degrees(M), r=R, q=a * (1 - e))
def from_elements(a, e, i, node, peri, M, mu=K2):
    i, O, w, M = map(math.radians, (i, node, peri, M)); E = M
    for _ in range(60): E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E); n = math.sqrt(mu / a ** 3); r = a * (1 - e * math.cos(E)); vx, vy = -a * a * n * math.sin(E) / r, a * a * n * math.sqrt(1 - e * e) * math.cos(E) / r
    P = np.array([math.cos(O) * math.cos(w) - math.sin(O) * math.sin(w) * math.cos(i), math.sin(O) * math.cos(w) + math.cos(O) * math.sin(w) * math.cos(i), math.sin(w) * math.sin(i)])
    Q = np.array([-math.cos(O) * math.sin(w) - math.sin(O) * math.cos(w) * math.cos(i), -math.sin(O) * math.sin(w) + math.cos(O) * math.cos(w) * math.cos(i), math.cos(w) * math.sin(i)])
    return ROT.T @ (x * P + y * Q), ROT.T @ (vx * P + vy * Q)
