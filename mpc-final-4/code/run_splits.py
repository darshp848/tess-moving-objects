"""Fit, leave-out tests and range of orbits with tools/splits.py (branch tools-1, not changed), for one ADES file.
  python run_splits.py FILE.psv OUT.json       (SPLITS = folder that holds splits.py, SPLITS_CACHE = folder with de440s.bsp)
Only additions here: station U90; a reader for files with several station blocks; a scan over all distances and radial speeds
WITHOUT the rule of splits.py that the orbit must be bound; errors of the elements; H; the place on 1 February 2027."""
import sys, os, json, math
sys.path.insert(0, os.environ.get('SPLITS', 'tools'))
import numpy as np, splits as S
from scipy.optimize import least_squares
from scipy.stats import chi2 as CHI2
S.STN['U90'] = (248.400110, .849450, .526507); S.STN['500'] = (0., 0., 0.); S.STN['809'] = (289.266260, .873440, -.486052)          # MPC list, read 25 December 2026
S.STN['X11'] = (289.596040, .909953, -.414324)          # VST, MPC list read through its web service, 25 December 2026; W84 in splits.py is the same as there
RT = 180 / np.pi


def read(f):
    P = []; h = None
    for l in open(f):
        l = l.rstrip('\n')
        if not l.strip() or l[0] in '#!': continue
        c = [x.strip() for x in l.split('|')]
        if c[0] == 'permID': h = c; continue
        P.append(dict(zip(h, c)))
    return sorted(P, key=lambda p: p['obsTime'])


def make(P, t0=None): return S.Obj(*[[p[k] for p in P] for k in ('obsTime', 'stn', 'ra', 'dec', 'rmsRA', 'rmsDec')], t0=t0)


def places(s, p):
    u = S.model(p, s.F, s.o0, s.k0, s.jd, s.obs, S.PT, S.PP, S.MASS); return np.c_[np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2]))]


def helio(s, p, jd):
    """Distance from the Sun at dates jd, au."""
    x, v = s.state(p); X = S.propagate(x, v, s.k0, np.asarray(jd, float), S.PT, S.PP, S.MASS)[:, :3]; return np.linalg.norm(X - S.K[0, 10].compute(jd).T / S.AU, axis=1)


def full(s, p, ep):
    x, v = s.state(p); q = S.propagate(x, v, s.k0, np.array([ep]), S.PT, S.PP, S.MASS)[0]; return kepler(q[:3], q[3:], ep)


def kepler(x, v, t):
    """Heliocentric ecliptic J2000 elements from a barycentric ICRF state (au, au/day)."""
    a, b = S.K[0, 10].compute_and_differentiate(t); x = S.RX @ (x - a / S.AU); v = S.RX @ (v - b / S.AU); G = S.GM; r = np.linalg.norm(x); h = np.cross(x, v); E = np.cross(v, h) / G - x / r; e = np.linalg.norm(E); A = 1 / (2 / r - v @ v / G)
    i = math.acos(h[2] / np.linalg.norm(h)); om = math.atan2(h[0], -h[1]); n = np.array([math.cos(om), math.sin(om), 0]); w = math.atan2(np.cross(n, E) @ h / np.linalg.norm(h), n @ E); nu = math.atan2(np.cross(E, x) @ h / np.linalg.norm(h), E @ x)
    M = None
    if e < 1: Ea = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2), math.sqrt(1 + e) * math.cos(nu / 2)); M = (Ea - e * math.sin(Ea)) * RT % 360
    return dict(a=A, e=e, i=i * RT, node=om * RT % 360, peri=w * RT % 360, M=M, q=h @ h / G / (1 + e), r=r)


def scan(s, c0, pbest):
    """Best chi-square at fixed distance (2.1 to 300 au from the telescope at the fit epoch) and fixed energy-free radial speed left free.
    No wall for bound orbits. Then: at fixed e >= 1 (penalty), the smallest chi-square."""
    w = 1 / s.sg; T = s.jd - s.t0; n = abs(T) < 60; D = 1 / pbest[4]; out = []
    A = np.stack([np.ones(n.sum()), T[n]], 1)
    def solve(rho, start):
        g = 1 / rho; sc = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-6])
        f = lambda z: np.nan_to_num((s.miss(np.r_[z[:4] * sc[:4], g, z[4] * sc[4]]) * w).ravel(), nan=1e6, posinf=1e6, neginf=-1e6)
        r = least_squares(f, np.r_[start[:4], start[5]] / sc, x_scale='jac', method='trf', max_nfev=60); z = r.x * sc; return 2 * r.cost, np.r_[z[:4], g, z[4]]
    for rho in np.unique(np.r_[2.1, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 30, 36, 42, 50, 60, 80, 120, 300, D]):
        best = None
        for gd in (pbest[5], 0., -1.5 * math.sqrt(2 * S.GM / rho) / rho, 1.5 * math.sqrt(2 * S.GM / rho) / rho):
            p = np.array([0, 0, 0, 0, 1 / rho, gd])
            for _ in range(4): k = np.linalg.lstsq(A, s.miss(p)[n] / S.AS, rcond=None)[0]; p[:2] += k[0]; p[2:4] += k[1]
            try: c, q = solve(rho, p)
            except Exception: continue
            if best is None or c < best[0]: best = (c, q)
        if best is None: continue
        e = kepler(*s.state(best[1]), s.t0)
        out.append(dict(distance_from_telescope=round(float(rho), 4), chi2=round(float(best[0]), 1), r=round(e['r'], 3), a=round(e['a'], 2), e=round(e['e'], 3)))
    sc = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-6, 1e-7]); z0 = pbest / sc; ub = None                 # least chi-square of an unbound orbit
    def f(z, W):
        p = z * sc; e = energy(s, p); return np.nan_to_num(np.r_[(s.miss(p) * w).ravel(), W * max(0., 1.0 - e)], nan=1e9, posinf=1e9, neginf=-1e9)
    for st in (z0, *[np.r_[z0[:5], k * math.sqrt(2 * S.GM * pbest[4]) * pbest[4] / sc[5]] for k in (-1., 1.)]):
        for W in (1e2, 1e3, 1e4, 1e5, 1e6, 1e7): r = least_squares(f, st, x_scale='jac', max_nfev=100, args=(W,), xtol=1e-12, ftol=1e-10); st = r.x
        if energy(s, st * sc) > .9995: c2 = float(((s.miss(st * sc) * w) ** 2).sum()); ub = c2 if ub is None else min(ub, c2)
    return out, ub


def energy(s, p): x, v = s.state(p); x = x - S.PP[s.k0, 0]; v = v - (S.PP[s.k0 + 1, 0] - S.PP[s.k0 - 1, 0]) / S.H; return v @ v * np.linalg.norm(x) / (2 * S.GM)


def main(f, out):
    P = read(f); s = make(P); R = S.analyse(s); p, c, cov = s.best; ep = s.t0; N = 2 * s.n; d = s.miss(p); z = d / s.sg; nm = P[0]['trkSub']
    el = full(s, p, ep); ks = ('a', 'e', 'i', 'node', 'peri', 'M', 'q', 'r'); G = []
    for j in range(6):
        h = min(1e-2 * math.sqrt(cov[j, j]), S.Obj.STEP[j]); e = np.zeros(6); e[j] = h; A, B = full(s, p + e, ep), full(s, p - e, ep); G.append([((A[k] - B[k] + 180) % 360 - 180 if k in ('node', 'peri', 'M') else A[k] - B[k]) / 2 / h for k in ks])
    G = np.array(G); sd = np.sqrt(np.diag(G.T @ cov @ G))
    # distance from the Sun at the times of the positions, over orbits inside 3 sigma (random directions pushed to the limit)
    rng = np.random.default_rng(4); D = 1 / np.sqrt(np.diag(cov)); w, V = np.linalg.eigh(cov * np.outer(D, D)); L = (V * np.sqrt(np.maximum(w, 0))) / D[:, None]; rr = [helio(s, p, s.jd)]; ran = [el]
    for _ in range(400):
        u = rng.normal(size=6); u *= 3 / np.linalg.norm(u)
        for _k in range(6):
            q = p + L @ u; dc = ((s.miss(q) / s.sg) ** 2).sum() - c
            if dc <= 9.5: break
            u *= .8
        if dc <= 9.5: rr.append(helio(s, q, s.jd)); ran.append(full(s, q, ep))
    grid, ub = scan(s, c, p)
    # place on 1 February 2027, 00:00 UTC, from the center of the Earth
    t = S.Obj(['2027-02-01T00:00:00Z'], ['500'], [0.], [0.], [1.], [1.], t0=s.t0); s2 = make(P); 
    def fut(q): u = S.model(q, s.F, s.o0, s.k0, t.jd, t.obs, S.PT, S.PP, S.MASS)[0]; return u
    u0 = fut(p); ra, de = math.degrees(math.atan2(u0[1], u0[0])) % 360, math.degrees(math.asin(u0[2])); F = S.frame(ra, de); J = np.array([(F[:2] @ (fut(p + e) - fut(p - e))) / 2 / h * S.AS for h, e in zip(s.STEP, np.diag(s.STEP))]).T; C = J @ cov @ J.T; w2, U = np.linalg.eigh(C)
    # H, G = 0.15
    Hs = {}; O = np.array([P[i] for i in range(len(P))]); rh = helio(s, p, s.jd)
    for i, q in enumerate(P):
        if not q.get('mag'): continue
        x, v = s.state(p); X = S.propagate(x, v, s.k0, s.jd[i:i + 1] - .0, S.PT, S.PP, S.MASS)[0, :3]; sun = S.K[0, 10].compute(s.jd[i]) / S.AU; a, b = X - s.obs[i], X - sun; da, db = np.linalg.norm(a), np.linalg.norm(b); al = math.acos(a @ b / da / db); th = math.tan(al / 2); ph = -2.5 * math.log10(.85 * math.exp(-3.33 * th ** .63) + .15 * math.exp(-1.87 * th ** 1.22))
        Hs.setdefault(q['band'], []).append((float(q['mag']) - 5 * math.log10(da * db) - ph, float(q['rmsMag'])))
    H = {b: dict(H=round(float(np.average([x[0] for x in v], weights=[1 / max(x[1], .05) ** 2 for x in v])), 2), positions=len(v), scatter=round(float(np.std([x[0] for x in v], ddof=1)), 2) if len(v) > 1 else None) for b, v in Hs.items()}
    pl = places(s, p); rr = np.array(rr); k = np.unravel_index(np.argmax(abs(z)), z.shape)
    json.dump(dict(object=nm, positions=s.n, nights=len(set(q['obsTime'][:10] + q['stn'] for q in P)), nights_splits=s.nights, first=P[0]['obsTime'], last=P[-1]['obsTime'], years=sorted({q['obsTime'][:4] for q in P}), epoch_jd_tdb=ep,
        elements=el, sigma=dict(zip(ks, map(float, sd))), chi2=c, dof=N - 6, chance=float(CHI2.sf(c, N - 6)), rms=float(np.sqrt((d ** 2).mean())), rms_ra=float(np.sqrt((d[:, 0] ** 2).mean())), rms_dec=float(np.sqrt((d[:, 1] ** 2).mean())), max_sigma=float(abs(z).max()), max_sigma_where=[P[k[0]]['obsTime'], P[k[0]]['stn'], ('RA', 'Dec')[k[1]]],
        lines=[dict(obsTime=q['obsTime'], stn=q['stn'], sub=q['obsSubID'], ra=float(a[0]), dec=float(a[1]), east=float(x[0]), north=float(x[1]), sig_e=float(y[0]), sig_n=float(y[1])) for q, a, x, y in zip(P, pl, d, z)], r_at_positions=[float(rr.min()), float(rr.max())], range_3sigma_splits=R['ranges_3sigma'], range_3sigma_draws={q: [float(min(e[q] for e in ran)), float(max(e[q] for e in ran))] for q in ('a', 'e', 'i', 'q', 'r')},
        scan=grid, chi2_best_unbound=ub, state=[float(x) for x in np.r_[s.state(p)]], state_frame='barycentric ICRF au, au/day at epoch', H_G015=H, place_2027_02_01=dict(ra=ra, dec=de, utc='2027-02-01T00:00:00', center='500', err_ra=math.sqrt(C[0, 0]), err_dec=math.sqrt(C[1, 1]), err_long=math.sqrt(w2[1]), err_short=math.sqrt(max(w2[0], 0)), pa_long=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180)), flags=R['flags'], splits=R), open(out, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    print(nm, s.n, s.nights, f'chi2 {c:.1f}/{N-6} p {CHI2.sf(c, N-6):.3f} rms {np.sqrt((d**2).mean()):.4f} max {abs(z).max():.2f}', 'flags', R['flags'], 'a %.3f e %.4f q %.3f' % (el['a'], el['e'], el['q']), 'unbound chi2', ub, 'r', rr.min(), rr.max())


if __name__ == '__main__': main(*sys.argv[1:])
