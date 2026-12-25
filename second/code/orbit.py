"""Orbit from ground positions (session mpc-1, copied by second-1; stations 809, G96, U90 added). Sun, Mercury to Neptune, Moon and Pluto as point masses at DE440s places; DOP853; light time;
real place of the telescope (MPC parallax constants). Own code. State: barycentric ICRF, au and au/day, at EP (JD TDB)."""
import json, numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.integrate import solve_ivp; from jplephem.spk import SPK; from astropy.time import Time
from astropy.coordinates import ITRS, GCRS, CartesianRepresentation; import astropy.units as u; from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'
K = SPK.open(__import__('os').environ.get('EPH','/tmp/claude-0/-home-user-tess-moving-objects/7edd44db-d283-58a8-81a0-b4bafd5c5ddd/scratchpad/de440s.bsp')); AU = 149597870.7; CL = 173.14463267424034; RE = 6378.137 / AU
GMS = 2.9591220828411956e-4
GM = np.array([GMS, 4.9125001948893182e-11, 7.2434523326441187e-10, 8.8876924467071022e-10, 1.0931894624024351e-11, 9.5495488297258119e-11, 2.8253458252257917e-7, 8.4597059933762903e-8, 1.2920265649682399e-8, 1.5243573478851939e-8, 2.1750964648933581e-12])
STN = {'W84': (289.193580, .865572, -.499793), 'V00': (248.399810, .849456, .526492), '695': (248.405330, .849504, .526425), 'T14': (204.531090, .941717, .337240), 'F51': (203.744090, .936241, .351543), '645': (254.179420, .841945, .538563), 'I41': (243.140220, .836322, .546875), 'G96': (249.211280, .845107, .533611), 'U90': (248.400110, .849450, .526507), '809': (289.266260, .873440, -.486052)}
def bodies(t):
    e = K[0, 3].compute(t); return np.array([K[0, 10].compute(t), K[0, 1].compute(t), K[0, 2].compute(t), e + K[3, 399].compute(t), e + K[3, 301].compute(t)] + [K[0, i].compute(t) for i in (4, 5, 6, 7, 8, 9)]) / AU
def rhs(t, y):
    s = y.reshape(-1, 6); B = bodies(t); d = B[None] - s[:, None, :3]; r = np.sqrt((d * d).sum(2)); a = ((GM / r**3)[:, :, None] * d).sum(1); return np.c_[s[:, 3:], a].ravel()
def orbit(X, ep, lo, hi):
    """X: (n, 6). Returns f(t) -> (n, 6)."""
    X = np.atleast_2d(X); kw = dict(method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True, max_step=60.)
    f = solve_ivp(rhs, (ep, max(hi, ep) + 1), X.ravel(), **kw).sol; b = solve_ivp(rhs, (ep, min(lo, ep) - 1), X.ravel(), **kw).sol
    return lambda t: (f(t) if t >= ep else b(t)).reshape(-1, 6)
def observer(utc, stn):
    """utc: ISO strings. Barycentric place of the telescope (au) and JD TDB."""
    t = Time([q.rstrip('Z') for q in utc], scale='utc'); jd = t.tdb.jd; O = []
    for k, (j, s) in enumerate(zip(jd, stn)):
        l, c, z = STN[s]; l = np.radians(l); R = 6378137.; g = ITRS(CartesianRepresentation(np.array([c * np.cos(l), c * np.sin(l), z]) * R * u.m), obstime=t[k]).transform_to(GCRS(obstime=t[k])).cartesian.xyz.to_value(u.au)
        O.append((K[0, 3].compute(j) + K[3, 399].compute(j)) / AU + g)
    return jd, np.array(O)
def sky(X, ep, jd, O):
    """Astrometric RA, Dec (deg) and distance: arrays (n states, n times, 3)."""
    f = orbit(X, ep, min(jd) - 1, max(jd)); n = len(np.atleast_2d(X)); out = np.zeros((n, len(jd), 3))
    for k, (j, o) in enumerate(zip(jd, O)):
        s = f(j - .12); r0 = np.linalg.norm(s[:, :3] - o, axis=1)
        for i in range(n):
            r = r0[i]; 
            for _ in range(4): D = f(j - r / CL)[i, :3] - o; r = np.linalg.norm(D)
            out[i, k] = np.degrees(np.arctan2(D[1], D[0])) % 360, np.degrees(np.arcsin(D[2] / r)), r
    return out
def diff(ra, de, r0, d0): return np.c_[((np.asarray(ra) - r0 + 180) % 360 - 180) * np.cos(np.radians(d0)) * 3600, (np.asarray(de) - d0) * 3600]
SC = np.r_[np.full(3, 1e-3), np.full(3, 1e-6)]
def fit(x, ep, jd, O, ra, de, sig, nit=12, damp=True):
    """sig (n, 2) arcsec. Gauss-Newton with step control. Returns state, covariance, residuals (measured minus orbit, arcsec), chi2."""
    lam = 1e-6
    def ev(x):
        S = sky(np.vstack([x] + [x + SC * (np.arange(6) == j) for j in range(6)]), ep, jd, O); r = diff(ra, de, S[0, :, 0], S[0, :, 1]); J = np.array([diff(S[j, :, 0], S[j, :, 1], S[0, :, 0], S[0, :, 1]) for j in range(1, 7)]); return r, (J / sig).reshape(6, -1).T
    r, A = ev(x); c = ((r / sig)**2).sum()
    for _ in range(nit):
        b = (r / sig).ravel(); n = np.sqrt((A * A).sum(0)); p = np.linalg.solve((A / n).T @ (A / n) + lam * np.eye(6), (A / n).T @ b) / n; x1 = x + p * SC; r1, A1 = ev(x1); c1 = ((r1 / sig)**2).sum()
        if c1 <= c + 1e-9: done = c - c1 < 1e-6; x, r, A, c = x1, r1, A1, c1; lam = max(lam * .01, 1e-15)
        else: done = c1 - c < 1e-6; lam = max(lam * 100, 1e-12)
        if done and lam < 1e-8: break
    n = np.sqrt((A * A).sum(0)); C = np.linalg.pinv((A / n).T @ (A / n), rcond=1e-15) / np.outer(n, n) * np.outer(SC, SC); return x, C, r, float(c)
def elements(x, ep, bary=False):
    if bary: r, w, mu = x[:3], x[3:], GM.sum()
    else: p, v = K[0, 10].compute_and_differentiate(ep); r, w, mu = x[:3] - p / AU, x[3:] - v / AU, GMS
    e = np.radians(23.43929111); R = np.array([[1, 0, 0], [0, np.cos(e), np.sin(e)], [0, -np.sin(e), np.cos(e)]]); r, w = R @ r, R @ w; R0 = np.linalg.norm(r); h = np.cross(r, w); H = np.linalg.norm(h); n = np.array([-h[1], h[0], 0]); ev = np.cross(w, h) / mu - r / R0; ec = np.linalg.norm(ev); a = 1 / (2 / R0 - w @ w / mu)
    node = np.degrees(np.arctan2(h[0], -h[1])) % 360; nh = n / np.linalg.norm(n); mh = np.cross(h / H, nh); peri = np.degrees(np.arctan2(ev @ mh, ev @ nh)) % 360; nu = np.arctan2(np.cross(ev, r) @ h / H, ev @ r)
    E = 2 * np.arctan2(np.sqrt(1 - ec) * np.sin(nu / 2), np.sqrt(1 + ec) * np.cos(nu / 2)); M = np.degrees(E - ec * np.sin(E)); return dict(a=a, e=ec, i=np.degrees(np.arccos(h[2] / H)), node=node, peri=peri, M=M % 360, q=a * (1 - ec), r=R0)
def elerr(x, C, ep, n=400, **k):
    w, V = np.linalg.eigh(C / np.outer(SC, SC)); Z = np.random.default_rng(3).normal(size=(n, 6)) * np.sqrt(np.maximum(w, 0)); E = [elements(x + SC * (V @ z), ep, **k) for z in Z]; o = elements(x, ep, **k); return {q: (float(o[q]), float(np.std([(e[q] - o[q] + 180) % 360 - 180 if q in ('node', 'peri', 'M') else e[q] for e in E]))) for q in o}
def predict(x, C, ep, jd, O):
    S = sky(np.vstack([x] + [x + SC * (np.arange(6) == j) for j in range(6)]), ep, jd, O); J = np.array([diff(S[j, :, 0], S[j, :, 1], S[0, :, 0], S[0, :, 1]) for j in range(1, 7)]); c = C / np.outer(SC, SC); return S[0], [J[:, k].T @ c @ J[:, k] for k in range(len(jd))]
def move(x, ep, to): f = orbit(x, ep, min(ep, to), max(ep, to)); return f(to)[0]
