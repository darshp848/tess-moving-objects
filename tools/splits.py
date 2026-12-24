"""Does one orbit hold when parts of the measurements are left out?

  python tools/splits.py POSITIONS [--name A1] [--out tools/results]      POSITIONS: ADES .psv, or the .json layout of tasks/mpc-report.md

Fits one orbit to all positions of an object. Then: odd and even positions, without each night, year and telescope, and without the
positions that pull hardest; each time the left-out places are predicted and compared (arcsec, and chance with the errors of the
prediction AND of the measurement). Gives the range of distance, orbit size, eccentricity and tilt over all orbits within 3 sigma,
and compares rival explanations (a night is another source; a telescope has a constant offset; a time error) by BIC.

Orbit model: Sun (with the four inner planets), Jupiter, Saturn, Uranus, Neptune from JPL DE440s; light time; true place of the
telescope. Six free numbers. The step scheme follows methods/linktool/link.py (branch lead). Good for objects beyond about 6 au.
The flag is version 3 of TOOLS-RULES.md: the total chi-square fails with the claimed errors, or a night misses by more than the scatter
of the OTHER nights allows (this names the night, but alone it is blind to two wrong nights), or no bound orbit fits.

The ideas (refits without parts of the data, the range over ANY allowed orbit, errors raised to the scatter, a rival with extra free
numbers judged by BIC) come from macrogrants/skydex, findings/code/gaia-dr4-5098635773927579904-dark-companion/ (analyze.py, orbit.py,
scan_test.py). MIT License, Copyright (c) 2026 skydex contributors, see tools/THIRD-PARTY.md. The code here is written anew.
"""
import argparse, json, os, sys, urllib.request, warnings
from pathlib import Path
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_v, '1')        # small matrices: one thread is faster
import numpy as np
from numba import njit
from scipy.stats import chi2 as CHI2, f as FD, norm, t as TD
warnings.filterwarnings('ignore')
from astropy.time import Time
from astropy.coordinates import ITRS, GCRS, CartesianRepresentation
import astropy.units as U
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'

AU, C, AS = 149597870.7, 173.14463267424, 180 / np.pi * 3600
GM = 0.00029591220828411951
MASS = np.array([1 + 1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708, 1 / 1047.3486, 1 / 3497.898, 1 / 22902.98, 1 / 19412.24])
H = 8                                                    # integration step, days
CACHE = Path(os.environ.get('SPLITS_CACHE', Path(__file__).resolve().parents[1] / 'work'))
# longitude, rho cos phi', rho sin phi': MPC list of observatory codes, read 24 December 2026
STN = {'W84': (289.193580, .865572, -.499793), '304': (289.308580, .875513, -.482346), '568': (204.5278, .94171, .33725), '645': (254.179420, .841945, .538563),
       '695': (248.405330, .849504, .526425), 'F51': (203.744090, .936241, .351543), 'F52': (203.744090, .936239, .351545), 'G96': (249.211280, .845107, .533611),
       'I41': (243.140220, .836322, .546875), 'T09': (204.523960, .941711, .337239), 'T12': (204.530540, .941733, .337201), 'T14': (204.531090, .941717, .337240),
       'V00': (248.399810, .849456, .526492)}


def _kernel():
    from jplephem.spk import SPK
    f = CACHE / 'de440s.bsp'
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urllib.request.urlopen('https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp', timeout=180).read())
    return SPK.open(str(f))


K = _kernel()
PT = np.arange(2451544.5, 2462502.5, H / 2)             # 2000 to 2029
_in = [K[0, i].compute(PT).T / AU for i in (10, 1, 2, 3, 4)]
_m = np.array([1, 1 / 6023600, 1 / 408523.71, 1 / 328900.56, 1 / 3098708])
PP = np.stack([sum(m * p for m, p in zip(_m, _in)) / _m.sum()] + [K[0, i].compute(PT).T / AU for i in (5, 6, 7, 8)], 1)


@njit(cache=True, error_model='numpy')
def _acc(x, k, P, M, a):
    a[:] = 0
    for j in range(M.size):
        d0, d1, d2 = P[k, j, 0] - x[0], P[k, j, 1] - x[1], P[k, j, 2] - x[2]
        r2 = d0 * d0 + d1 * d1 + d2 * d2 + 1e-7
        w = GM * M[j] / (r2 * np.sqrt(r2))
        a[0] += w * d0; a[1] += w * d1; a[2] += w * d2


@njit(cache=True, error_model='numpy')
def propagate(x0, v0, k0, ts, tg, P, M):
    if ts.min() < tg[2] + 2 * H or ts.max() > tg[-3] - 2 * H: raise ValueError('date outside 2000 to 2029')
    """Positions and velocities at times ts (RK4 outward from grid point k0, Hermite between steps)."""
    n = ts.size; out = np.empty((n, 6)); a = np.empty(3); b = np.empty(3); c = np.empty(3); d = np.empty(3)
    for sgn in (1, -1):
        x = x0.copy(); v = v0.copy(); k = k0; far = -1.0
        for i in range(n):
            u = (ts[i] - tg[k0]) * sgn
            if u >= 0: far = max(far, u)
        h = float(H * sgn); s = 0.0
        while s <= far:
            _acc(x, k, P, M, a)
            x2 = x + h / 2 * v; v2 = v + h / 2 * a; _acc(x2, k + sgn, P, M, b)
            x3 = x + h / 2 * v2; v3 = v + h / 2 * b; _acc(x3, k + sgn, P, M, c)
            x4 = x + h * v3; v4 = v + h * c; _acc(x4, k + 2 * sgn, P, M, d)
            xn = x + h / 6 * (v + 2 * v2 + 2 * v3 + v4); vn = v + h / 6 * (a + 2 * b + 2 * c + d)
            for i in range(n):
                u = (ts[i] - tg[k0]) * sgn
                if u >= s and u < s + H:
                    q = (u - s) / H
                    for j in range(3):
                        out[i, j] = (1 + 2 * q) * (1 - q) ** 2 * x[j] + q * (1 - q) ** 2 * h * v[j] + q * q * (3 - 2 * q) * xn[j] + q * q * (q - 1) * h * vn[j]
                        out[i, 3 + j] = v[j] + q * (vn[j] - v[j])
            x = xn; v = vn; k += 2 * sgn; s += H
    return out


@njit(cache=True, error_model='numpy')
def model(p, F, o0, k0, ts, obs, tg, P, M):
    """p = tangent-plane a, b [rad], da, db [rad/d], g = 1/distance, gd = radial speed/distance. Unit vectors from the telescope."""
    rho = 1 / p[4]; x = np.empty(3); v = np.empty(3)
    for i in range(3):
        u = p[0] * F[0, i] + p[1] * F[1, i] + F[2, i]
        x[i] = o0[i] + rho * u; v[i] = rho * (p[2] * F[0, i] + p[3] * F[1, i]) + rho * p[5] * u
    n = ts.size; te = ts - rho / C; X = propagate(x, v, k0, te, tg, P, M); D = np.empty((n, 3))
    for i in range(n):
        dt = 0.0
        for _ in range(4):
            for j in range(3): D[i, j] = X[i, j] + dt * X[i, 3 + j] - obs[i, j]
            dt = ts[i] - np.sqrt((D[i] ** 2).sum()) / C - te[i]
        D[i] /= np.sqrt((D[i] ** 2).sum())
    return D


def earth(jd): return (K[0, 3].compute(jd) + K[3, 399].compute(jd)).T / AU


def site(utc, stn):
    """JD (TDB) and barycentric place (au) of the telescope."""
    t = Time([q.rstrip('Z') for q in utc], scale='utc'); L, c, s = np.array([STN[q] for q in stn]).T; L = np.radians(L); R = 6378137. * U.m
    g = ITRS(CartesianRepresentation(c * np.cos(L) * R, c * np.sin(L) * R, s * R), obstime=t).transform_to(GCRS(obstime=t)).cartesian.xyz.to_value(U.au).T
    return t.tdb.jd, earth(t.tdb.jd) + g


def frame(ra, de):
    r, d = np.radians(ra), np.radians(de)
    return np.array([[-np.sin(r), np.cos(r), 0], [-np.sin(d) * np.cos(r), -np.sin(d) * np.sin(r), np.cos(d)], [np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]])


class Obj:
    """All positions of one object. A fit can use a part of them (mask) and extra linear terms (E)."""
    def __init__(s, utc, stn, ra, de, sra, sde, t0=None):
        o = np.argsort(utc); s.utc, s.stn = [np.array(q)[o] for q in (utc, stn)]; s.ra, s.de, s.sr, s.sd = [np.array(q, float)[o] for q in (ra, de, sra, sde)]
        s.n = len(s.ra); s.jd, s.obs = site(s.utc, s.stn)
        if t0 is None:                                       # epoch: the date with most other dates within 60 days, then the one nearest the middle
            d = np.unique(np.round(s.jd, 1)); t0 = min(d, key=lambda q: (-(abs(d - q) < 60).sum(), abs(q - s.jd.mean())))
        s.k0 = int(np.argmin(abs(PT - t0))); s.t0 = PT[s.k0]
        s.o0 = earth(np.array([s.t0]))[0]; j = np.argmin(abs(s.jd - s.t0)); s.F = frame(s.ra[j], s.de[j]); s.Fi = np.array([frame(a, b) for a, b in zip(s.ra, s.de)])
        # a night: same telescope, gaps under half a day
        s.night = np.zeros(s.n, int); last = {}; m = -1
        for i in range(s.n):
            q = last.get(s.stn[i])
            if q is not None and s.jd[i] - s.jd[q] < .5: s.night[i] = s.night[q]
            else: m += 1; s.night[i] = m
            last[s.stn[i]] = i
        s.nights = m + 1; s.year = np.array([int(q[:4]) for q in s.utc]); s.sg = np.c_[s.sr, s.sd]; s.ep = s.t0           # ep: date for which elements are given

    def label(s, k): i = np.where(s.night == k)[0][0]; return f'{s.utc[i][:10]} {s.stn[i]}'

    def miss(s, p):
        """measured minus orbit, arcsec east and north, for all positions"""
        u = model(p, s.F, s.o0, s.k0, s.jd, s.obs, PT, PP, MASS); q = np.einsum('ijk,ik->ij', s.Fi, u); return -q[:, :2] / np.maximum(q[:, 2:], .1) * AS

    def wall(s, p):
        """Keeps the orbit bound."""
        x, v = s.state(p); x = x - PP[s.k0, 0]; v = v - (PP[s.k0 + 1, 0] - PP[s.k0 - 1, 0]) / H; return 1e3 * max(0., v @ v * np.linalg.norm(x) / (2 * GM) - .9995)

    def state(s, p): u = p[0] * s.F[0] + p[1] * s.F[1] + s.F[2]; return s.o0 + u / p[4], (p[2] * s.F[0] + p[3] * s.F[1] + p[5] * u) / p[4]

    def el(s, p):
        x, v = s.state(p)
        if s.ep != s.t0: q = propagate(x, v, s.k0, np.array([s.ep]), PT, PP, MASS)[0]; x, v = q[:3], q[3:]
        return elements(x, v, s.ep)

    STEP = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-6, 1e-7])

    def jac(s, p): return np.stack([(s.miss(p + e) - s.miss(p - e)) / 2 / h for h, e in zip(s.STEP, np.diag(s.STEP))], 2)          # (n, 2, 6)

    def lm(s, p, m, E=None, it=30):
        """Least squares on the positions in mask m. E (2 x number, columns): extra linear terms in sigma, solved with the orbit."""
        w = 1 / s.sg[m]; Q = None if E is None else np.linalg.qr(E)[0]; pr = (lambda a: a) if Q is None else (lambda a: a - Q @ (Q.T @ a))
        f = lambda p: np.r_[pr((s.miss(p)[m] * w).ravel()), s.wall(p)]
        def jw(p, r):
            J = pr((s.jac(p)[m] * w[:, :, None]).reshape(-1, 6)); h = 1e-9; return np.r_[J, [[(s.wall(p + e) - r[-1]) / a for a, e in zip(s.STEP, np.diag(s.STEP))]]]
        lam, r = 1e-4, f(p); c = r @ r
        for _ in range(it):
            J = jw(p, r); sc = 1 / np.sqrt((J * J).sum(0) + 1e-30); A = (J * sc).T @ (J * sc); g = sc * (J.T @ r); ok = False
            for _ in range(9):
                q = p - sc * np.linalg.solve(A + lam * np.eye(6), g)
                if 1 / 3000 < q[4] < 1 / 2 and abs(q[5]) < .05:
                    rq = f(q); cq = rq @ rq
                    if np.isfinite(cq) and cq <= c: ok = True; break
                lam = max(lam, 1e-9) * 8
            if not ok: break
            d = c - cq; p, r, c = q, rq, cq; lam /= 20
            if d < 1e-5: break
        J = jw(p, r)[:-1]; sc = 1 / np.sqrt((J * J).sum(0) + 1e-30); cov = np.linalg.pinv((J * sc).T @ (J * sc), rcond=1e-14) * np.outer(sc, sc)
        return p, float(r[:-1] @ r[:-1]), cov

    def fit(s, m=None, start=None, E=None, nbest=8):
        """Best orbit. Without a start: grid of distance and radial speed, each matched to the dates near the epoch; then the other dates
        are brought in with errors of 600, 30, 1 and 0 arcsec added. (A direct start failed on A14, whose nights lie 9 years apart.)"""
        m = np.ones(s.n, bool) if m is None else m
        if start is not None: return s.lm(start, m, E)
        T = s.jd - s.t0; w = 60.
        while len(set(s.night[m & (abs(T) < w)])) < 2 and w < 1e4: w *= 1.5
        near = m & (abs(T) < w); A = np.stack([np.ones(near.sum()), T[near]], 1); P = []; sg = s.sg.copy(); best = None
        for rho in np.geomspace(6, 130, 26):
            for f in (-.8, -.5, -.2, 0, .2, .5, .8):
                g = 1 / rho; p = np.array([0, 0, 0, 0, g, f * np.sqrt(2 * GM * g) * g])
                for _ in range(4): k = np.linalg.lstsq(A, s.miss(p)[near] / AS, rcond=None)[0]; p[:2] += k[0]; p[2:4] += k[1]
                c = np.hypot(*s.miss(p)[m].T).max() / 3600 + s.wall(p)
                if np.isfinite(c): P.append((c, tuple(p)))
        P.sort()
        for j, (c, p) in enumerate(P[:nbest] + P[nbest:nbest * 5:5]):
            p = np.array(p)
            try:
                for fl in (600., 30., 1.): s.sg = np.where(near[:, None], sg, np.hypot(sg, fl)); p = s.lm(p, m)[0]
            except np.linalg.LinAlgError: continue
            finally: s.sg = sg
            q = s.lm(p, m, E)
            if best is None or q[1] < best[1] - 1e-3: best = q
            if best[1] < CHI2.ppf(.99, max(2 * m.sum() - 6, 1)) or (j >= 3 and abs(q[1] - best[1]) < 1e-2 * best[1]): break
        return best

    def predict(s, fitted, out, tries=1):
        """Joint test of the left-out positions: mean miss, predicted error, chance; errors of prediction and measurement.
        p: errors as claimed. p2: the larger of p and the F-test chance, which raises the errors to the scatter of the positions kept.
        notice: smallest miss (arcsec, one position, worst direction) that rule b2 would flag."""
        p, c0, cov = fitted; df = 2 * (s.n - len(out)) - 6; d = s.miss(p)[out]; J = s.jac(p)[out].reshape(-1, 6); V = J @ cov @ J.T; M = V + np.diag((s.sg[out] ** 2).ravel()); y = d.ravel(); c = float(y @ np.linalg.solve(M, y)); k = len(y)
        one = [np.sqrt(np.linalg.eigvalsh(V[2 * i:2 * i + 2, 2 * i:2 * i + 2]).max()) for i in range(k // 2)]; pr = float(CHI2.sf(c, k)); mm = M[:2, :2]
        k0 = c0 / df if df > 0 else np.inf; p2 = max(pr, float(FD.sf(c / k / max(k0, 1e-9), k, df))) if df > 0 else 1.; lim = .001 / tries
        need = max(CHI2.isf(lim, k), k * k0 * FD.isf(lim, k, df)) if df > 0 else np.inf; big = np.sqrt(need * np.linalg.eigvalsh(M).max() / (k // 2)) if np.isfinite(need) else np.inf
        return dict(n=k // 2, east=float(d[:, 0].mean()), north=float(d[:, 1].mean()), miss=float(np.hypot(*d.mean(0))), pred_err=float(np.median(one)), chi2=c, p=pr, sigma=float(norm.isf(max(pr, 1e-300) / 2)), p2=p2, notice=float(big),
                    area=float(np.pi * CHI2.isf(.0027, 2) * np.sqrt(np.linalg.det(mm))))


OBL = np.radians(84381.448 / 3600)
RX = np.array([[1, 0, 0], [0, np.cos(OBL), np.sin(OBL)], [0, -np.sin(OBL), np.cos(OBL)]])


def elements(x, v, t):
    """Heliocentric, ecliptic J2000."""
    a, b = K[0, 10].compute_and_differentiate(t); x = RX @ (x - a / AU); v = RX @ (v - b / AU); r = np.linalg.norm(x); h = np.cross(x, v); e = np.linalg.norm(np.cross(v, h) / GM - x / r); A = 1 / (2 / r - v @ v / GM)
    return dict(r=r, a=A, e=e, i=np.degrees(np.arccos(h[2] / np.linalg.norm(h))), q=(h @ h) / GM / (1 + e))


def ranges(s, fitted, m=None, lim=9., n=400, seed=1):
    """Smallest and largest r, a, e, i, q over all orbits with chi-square within `lim` of the best, errors raised to the scatter.
    From each best orbit the limit surface is followed towards the extreme of each number; random directions are a cross-check."""
    m = np.ones(s.n, bool) if m is None else m; p0, c0, cov = fitted; w = 1 / s.sg[m]; k = max(1., c0 / max(2 * m.sum() - 6, 1)); lim = lim if k == 1 else float(TD.isf(norm.sf(lim ** .5), 2 * m.sum() - 6)) ** 2; D = 1 / np.sqrt(np.diag(cov)); ew, ev = np.linalg.eigh(cov * np.outer(D, D)); L = (ev * np.sqrt(np.maximum(ew, 0))) / D[:, None]
    el = s.el; ch = lambda p: (((s.miss(p)[m] * w) ** 2).sum() - c0) / k; keys = ('r', 'a', 'e', 'i', 'q'); P = [p0]; rng = np.random.default_rng(seed)
    def edge(z):                                            # largest step along z (unit, in sigma) that stays allowed and bound
        z = z / np.linalg.norm(z); lo, hi = 0., 3 * np.sqrt(k)
        good = lambda u: (lambda p: 1 / 3000 < p[4] < .5 and ch(p) <= lim and elements(*s.state(p), s.t0)['e'] < 1)(p0 + L @ (z * u))
        for _ in range(6):
            if not good(hi): break
            lo, hi = hi, hi * 1.5
        for _ in range(12):
            u = (lo + hi) / 2; lo, hi = (u, hi) if good(u) else (lo, u)
        return p0 + L @ (z * lo)
    for q in keys:
        for sg in (1, -1):
            p = p0
            for _ in range(4):
                h = .02; g = np.array([(el(p + L[:, j] * h)[q] - el(p - L[:, j] * h)[q]) / 2 / h for j in range(6)])
                if not np.isfinite(g).all() or not np.linalg.norm(g): break
                p = edge(sg * g); P.append(p)
    for _ in range(n // 10): P.append(edge(rng.normal(size=6)))
    V = [el(p) for p in P]; b = V[0]; return {q: [float(b[q]), float(np.nanmin([v[q] for v in V])), float(np.nanmax([v[q] for v in V]))] for q in keys}, float(k)


def analyse(s, full=True):
    N = 2 * s.n; f = s.fit(); R = dict(positions=s.n, nights=s.nights, arc_years=round(float(np.ptp(s.jd)) / 365.25, 2), stations=sorted(set(map(str, s.stn))), epoch_jd_tdb=float(s.ep)); p, c, cov = f; dof = N - 6
    d = s.miss(p); R['fit'] = dict(chi2=round(c, 2), dof=dof, p=float(CHI2.sf(c, dof)), rms_arcsec=round(float(np.sqrt((d ** 2).mean())), 4), elements={k: float(v) for k, v in s.el(p).items()}); R['bound'] = bool(R['fit']['elements']['e'] < 1 and s.wall(p) == 0)
    def leave(out, name):
        m = ~out; q = dict(left_out=name)
        if m.sum() < 4 or len(set(s.night[m])) < 3: return q | dict(test='too few left')
        g = s.fit(m, start=p); q |= s.predict(g, np.where(out)[0], s.nights); e = s.el(g[0]); q |= dict(chi2_rest=round(g[1], 2), dof_rest=int(2 * m.sum() - 6), r=float(e['r']), a=float(e['a']), e=float(e['e']), i=float(e['i']))
        if q['pred_err'] > 30: q['test'] = 'too loose'
        return q
    R['without_night'] = [leave(s.night == k, s.label(k)) for k in range(s.nights)]; ok = [q for q in R['without_night'] if 'p' in q]; lim = .001 / s.nights
    # rivals. BIC = chi-square + (free numbers) ln(N); a choice among n nights costs 2 ln(n) more
    B = []; L = np.log(N); bic = lambda c1, k, tries=1: round(float(c - c1 - k * L - 2 * np.log(tries)), 1)
    for j in range(s.nights):
        o = s.night == j; m = ~o; T = s.jd[o] - s.jd[o].mean(); k = 2 if o.sum() == 1 else 4; ci = 0.
        if m.sum() < 4 or len(set(s.night[m])) < 3: continue
        if o.sum() > 1:
            for a in (0, 1): w = 1 / s.sg[o, a]; A = np.stack([np.ones(len(T)), T], 1) * w[:, None]; y = d[o, a] * w; ci += float(((y - A @ np.linalg.lstsq(A, y, rcond=None)[0]) ** 2).sum())
        g = s.fit(m, start=p); B.append(dict(rival='night is another source', which=s.label(j), better_by_BIC=bic(g[1] + ci, k, s.nights)))
    if full:
        al = np.ones(s.n, bool); h = 1e-3; jd0, ob0 = s.jd, s.obs; ve = (earth(s.jd + h) - earth(s.jd - h)) / 2 / h; m0 = s.miss(p); s.jd = jd0 + h; s.obs = ob0 + ve * h; m1 = s.miss(p); s.jd, s.obs = jd0, ob0; vel = (m1 - m0) / h
        for st in sorted(set(s.stn)):
            o = s.stn == st
            if o.all(): continue
            E = np.zeros((s.n, 2, 2)); E[o, 0, 0] = 1 / s.sg[o, 0]; E[o, 1, 1] = 1 / s.sg[o, 1]; E = E.reshape(-1, 2); g = s.fit(al, start=p, E=E); r = ((s.miss(g[0])) / s.sg).ravel(); of = np.linalg.lstsq(E, r, rcond=None)[0]; B.append(dict(rival='telescope has a constant offset', which=str(st), better_by_BIC=bic(g[1], 2), offset_arcsec=[round(float(v), 3) for v in of]))
        for nm, o in [(f'telescope {st}', s.stn == st) for st in sorted(set(s.stn)) if len(set(s.stn)) > 1] + [(s.label(j), s.night == j) for j in range(s.nights)]:
            E = np.where(o[:, None], vel / s.sg, 0).reshape(-1, 1); g = s.fit(al, start=p, E=E); r = (s.miss(g[0]) / s.sg).ravel(); of = np.linalg.lstsq(E, r, rcond=None)[0][0]; B.append(dict(rival='time error', which=nm, better_by_BIC=bic(g[1], 1, 1 if nm[:4] == 'tele' else s.nights), seconds=round(float(-of * 86400), 1)))
        # groups of nights (a gap of 60 days or more between them): how far could the whole group lie elsewhere and still fit one orbit?
        gr = np.r_[0, np.cumsum(np.diff(s.jd) > 60)]; R['groups'] = []; Jw = (s.jac(p) / s.sg[:, :, None]).reshape(-1, 6); zz = (d / s.sg).ravel()
        for j in range(gr.max() + 1):
            o = gr == j; E = np.zeros((s.n, 2, 2)); E[o, 0, 0] = 1 / s.sg[o, 0]; E[o, 1, 1] = 1 / s.sg[o, 1]; M = np.c_[Jw, E.reshape(-1, 2)]; sc = 1 / np.sqrt((M * M).sum(0) + 1e-30); V = np.linalg.pinv((M * sc).T @ (M * sc), rcond=1e-14) * np.outer(sc, sc); x = V @ M.T @ zz; w, U = np.linalg.eigh(V[6:, 6:]); of = x[6:]; c2 = float(of @ np.linalg.solve(V[6:, 6:], of))
            free = gr.max() == 0; R['groups'].append(dict(group=f'{s.utc[o][0][:10]} to {s.utc[o][-1][:10]}', nights=len(set(s.night[o])), could_shift_3sigma=None if free else float(3 * np.sqrt(w[1] * max(1., c / dof))), across=None if free else float(3 * np.sqrt(w[0] * max(1., c / dof))), offset=[float(v) for v in of], p=float(CHI2.sf(c2, 2))))
        i = np.arange(s.n); R['odd_even'] = [leave(i % 2 == 1, 'odd ones left out'), leave(i % 2 == 0, 'even ones left out')]
        R['without_year'] = [leave(s.year == y, str(y)) for y in sorted(set(s.year))]; R['without_telescope'] = [leave(s.stn == t, str(t)) for t in sorted(set(s.stn))] if len(set(s.stn)) > 1 else []
        # influence of one position: shift of the orbit when it is left out, in sigma of the orbit (Cook)
        J = (s.jac(p) / s.sg[:, :, None]); z = d / s.sg; W = []
        iv = np.linalg.pinv(cov, rcond=1e-14)
        for j in range(s.n): Hh = J[j] @ cov @ J[j].T; dp = cov @ J[j].T @ np.linalg.solve(np.eye(2) - Hh + 1e-9 * np.eye(2), z[j]); W.append(float(dp @ iv @ dp))
        o = np.argsort(W)[::-1]; R['without_influential'] = [leave(np.isin(i, o[:k]), ', '.join(s.utc[j][:16] for j in o[:k])) for k in range(1, max(1, min(3, s.n // 4)) + 1)]
        R['ranges_3sigma'], R['errors_raised_by'] = ranges(s, f); R['errors_raised_by'] = round(R['errors_raised_by'] ** .5, 2)
    R['rivals'] = sorted(B, key=lambda q: -q['better_by_BIC'])
    # flags: version 2 decides; version 1 (failed its test) is kept as a statement about the claimed errors
    v1 = []; w = min(ok, key=lambda q: q['p'], default=None)
    if R['fit']['p'] < .001: v1.append('a: one orbit fits badly with the claimed errors')
    if w and w['p'] < lim: v1.append(f"b: {w['left_out']} misses its predicted place, claimed errors")
    x = max((q for q in B if q['rival'][0] == 'n'), key=lambda q: q['better_by_BIC'], default=None)
    if x and x['better_by_BIC'] > 10: v1.append(f"c: {x['which']} is better explained as another source, claimed errors")
    fl = ['a: one orbit does not fit with the claimed errors (a wrong night, or errors too small)'] if R['fit']['p'] < .001 else []; y = min(ok, key=lambda q: q['p2'], default=None)
    if y and y['p2'] < lim: fl.append(f"b2: {y['left_out']} misses its predicted place by more than the scatter of the others allows")
    if not R['bound']: fl.append('d: no bound orbit'); v1.append('d: no bound orbit')
    R['flags_v1'] = v1; R['suspect_v1'] = x['which'] if x and v1 else None
    R['flags'] = fl; R['suspect'] = y['left_out'] if y and fl else None; R['named_doubts'] = [q for q in R['rivals'] if q['better_by_BIC'] > 10 and q['rival'][0] != 'n']; R['weakly_tested_nights'] = [q['left_out'] for q in R['without_night'] if 'p' not in q or not q['notice'] < 5]
    s.best = f; return R


def read(f):
    f = Path(f)
    if f.suffix == '.json': P = json.load(open(f))['positions']; q = [[p[k] for p in P] for k in ('utc_mid', 'stn', 'ra_deg', 'dec_deg', 'rms_ra', 'rms_dec')]
    else:
        L = [l.rstrip('\n') for l in open(f) if l.strip() and l[0] not in '#!']; h = [x.strip() for x in L[0].split('|')]; P = [dict(zip(h, [x.strip() for x in l.split('|')])) for l in L[1:]]; q = [[p[k] for p in P] for k in ('obsTime', 'stn', 'ra', 'dec', 'rmsRA', 'rmsDec')]
    return Obj(*q)


def nt(v): return f'{v:.2f}' if v < 100 else 'over 100'


def text(R, name):
    """One page for a reader."""
    f = R['fit']; g = R['ranges_3sigma']; t = [f"# {name}: does one orbit hold when parts are left out?", '', f"Made by `tools/splits.py`, an AI-written program; no astronomer has checked it. {R['positions']} positions, {R['nights']} nights, {R['arc_years']} years, stations {', '.join(R['stations'])}. Ground positions only, errors as claimed.", '',
         f"**Result: {'FLAGGED: ' + '; '.join(R['flags']) if R['flags'] else 'not flagged'}.** All together: chi-square {f['chi2']} for {f['dof']} (chance {f['p']:.2g}), rms {f['rms_arcsec']:.3f} arcsec." + (' Doubt about the claimed errors: ' + '; '.join(R['flags_v1']) + '.' if R['flags_v1'] and not R['flags'] else ''), '',
         '| | best | smallest | largest (any orbit within 3 sigma) |', '|---|---|---|---|'] + [f"| {n} | {g[k][0]:.{d}f} | {g[k][1]:.{d}f} | {g[k][2]:.{d}f} |" for k, n, d in (('r', 'distance from the Sun, au', 3), ('a', 'size of the orbit, au', 2), ('e', 'eccentricity', 4), ('i', 'tilt, deg', 4), ('q', 'closest to the Sun, au', 2))]
    t += ['', f"At JD {R['epoch_jd_tdb']} (TDB), measured from the Sun; the planets make these numbers swing with the date, so compare only values for the same date. Errors raised by {R['errors_raised_by']} to match the scatter. In tests with known objects the range of the tilt was too narrow in 7 to 12% of cases, by about 0.0001 deg; the other ranges held in 97% or more.", '', '| Left out | n | miss, arcsec | error of the prediction | sigma (claimed errors) | orbit size of the rest | would notice a miss of |', '|---|---|---|---|---|---|---|']
    for q in R['odd_even'] + R['without_night'] + R['without_year'] + R['without_telescope'] + [dict(q, left_out='strongest pull: ' + q['left_out']) for q in R['without_influential']]:
        t.append(f"| {q['left_out']} | " + (f"{q['n']} | {q['miss']:.2f} | {q['pred_err']:.2f} | {q['sigma']:.1f}{' (too loose)' if 'test' in q else ''} | {q['a']:.2f} | {nt(q['notice'])} |" if 'p' in q else f"- | {q['test']} | | | | |"))
    t += ['', 'Rivals, best of each kind (positive: the rival wins; over 10 counts). A large offset or time beside a negative number only means that these positions cannot tell it from a change of the orbit:', '']; seen = set()
    for q in R['rivals']:
        if q['rival'][0] == 'c': continue
        if q['rival'] in seen: continue
        seen.add(q['rival']); t.append(f"- {q['rival']} ({q['which']}): {q['better_by_BIC']:+.1f}" + (f", {q['seconds']} s" if 'seconds' in q else '') + (f", {q['offset_arcsec']} arcsec" if 'offset_arcsec' in q else ''))
    t += ['', 'Groups of nights (60 days or more apart). How far could a whole group lie elsewhere, and one orbit would still fit within 3 sigma? This is about the place alone: the motion inside a group is a separate test, not shown here. Counted from the best fitting shift, not from the measured place.', '', '| Group | nights | worst direction, arcsec | best direction, arcsec |', '|---|---|---|---|'] + [f"| {q['group']} | {q['nights']} | {nt(q['could_shift_3sigma'])} | {nt(q['across'])} |" for q in R['groups'] if q['could_shift_3sigma'] is not None]
    if R['weakly_tested_nights']: t += ['', f"Weakly tested nights (a wrong source up to 5 arcsec off, or farther, would not be flagged): {', '.join(R['weakly_tested_nights'])}."]
    return '\n'.join(t) + '\n'


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('file'); a.add_argument('--name'); a.add_argument('--out'); a.add_argument('--epoch', type=float, help='JD (TDB) for the elements; default: the epoch in the .json, else the middle date'); a = a.parse_args(); nm = a.name or Path(a.file).stem; s = read(a.file)
    if a.epoch is None and a.file.endswith('.json'): o = json.load(open(a.file))['orbit']; a.epoch = next((float(o[k]) for k in ('epoch_jd_tdb', 'epoch_jd') if k in o), None)
    if a.epoch: s.ep = a.epoch
    R = analyse(s); T = text(R, nm); print(T)
    if a.out: o = Path(a.out); o.mkdir(parents=True, exist_ok=True); (o / f'{nm}.md').write_text(T); json.dump(R, open(o / f'{nm}.json', 'w'), indent=1)
