"""Reviewer's own orbit fit: Sun + 8 planet systems as point masses (DE440s), DOP853, six free numbers (barycentric state).
Usage: python rorb.py DE440S.bsp OBS.json OUT.json"""
import sys, json, numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import chi2 as CH
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
warnings.simplefilter('ignore')
K = SPK.open(sys.argv[1]); AU = 149597870.7; C = 299792.458 * 86400 / AU
GM = np.array([1.32712440041279419e11, 22031.868551, 324858.592, 403503.235625, 42828.375816, 126712764.1, 37940584.8418, 5794556.4, 6836527.10058]) * 86400 ** 2 / AU ** 3
BOD = [10, 1, 2, 3, 4, 5, 6, 7, 8]
def body(b, jd): return np.asarray(K[0, b].compute(jd)) / AU
def earth(jd): return (np.asarray(K[0, 3].compute(jd)) + np.asarray(K[3, 399].compute(jd))) / AU
def rhs(t, y):
    a = np.zeros(3)
    for g, b in zip(GM, BOD): d = y[:3] - body(b, t); a -= g * d / np.linalg.norm(d) ** 3
    return np.r_[y[3:], a]
SITE = {'W84': (-70.8065, -30.1690, 2207), 'T14': (-155.4688, 19.8253, 4204), '645': (-105.8203, 32.7803, 2788)}
class Obs:
    def __init__(s, O):
        s.O = O; t = Time([o['mjd'] for o in O], format='mjd', scale='utc'); s.jd = t.tdb.jd; s.n = len(O)
        s.obs = np.zeros((s.n, 3))
        for i, o in enumerate(O):
            lo, la, h = SITE[o['stn']]; p, v = EarthLocation.from_geodetic(lo * u.deg, la * u.deg, h * u.m).get_gcrs_posvel(t[i]); s.obs[i] = earth(s.jd[i]) + p.xyz.to_value(u.au)
        s.ra = np.radians([o['ra'] for o in O]); s.de = np.radians([o['dec'] for o in O]); s.sg = np.array([o['err'] for o in O], float); s.t0 = 2457900.5
        s.year = np.array([o['utc'][:4] for o in O])
    def sky(s, p, jd=None, obs=None):
        jd = s.jd if jd is None else jd; obs = s.obs if obs is None else obs
        lo, hi = min(jd.min(), s.t0) - 2, max(jd.max(), s.t0) + 2; S = []
        for a, b in ((s.t0, lo), (s.t0, hi)): S.append(solve_ivp(rhs, (a, b), p, method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True).sol)
        out = np.zeros((len(jd), 2))
        for i, t in enumerate(jd):
            lt = 0
            for k in range(3): x = (S[0] if t - lt < s.t0 else S[1])(t - lt)[:3] - obs[i]; lt = np.linalg.norm(x) / C
            out[i] = np.arctan2(x[1], x[0]), np.arcsin(x[2] / np.linalg.norm(x))
        return out
    def res(s, p, m=None):
        c = s.sky(p); r = np.c_[(s.ra - c[:, 0] + np.pi) % (2 * np.pi) - np.pi, s.de - c[:, 1]]; r[:, 0] *= np.cos(s.de); r = np.degrees(r) * 3600
        return r if m is None else (r / s.sg)[m].ravel()
    def fit(s, p0, m=None):
        m = np.ones(s.n, bool) if m is None else m; p = np.array(p0, float); lam = 1e-3; c = (s.res(p, m) ** 2).sum()
        for it in range(40):                                  # damped Gauss-Newton with central-difference derivatives
            J = (-s.jac_all(p) / s.sg[:, :, None])[m].reshape(-1, 6); r = s.res(p, m); sc = np.sqrt((J * J).sum(0)); Js = J / sc; H = Js.T @ Js; g = Js.T @ r; done = False
            while lam < 1e8:
                q = p - np.linalg.solve(H + lam * np.eye(6), g) / sc; cn = (s.res(q, m) ** 2).sum()
                if cn <= c: done = c - cn < 1e-6; p, c = q, cn; lam = max(lam / 10, 1e-9); break
                lam *= 10
            else: break
            if done: break
        J = (-s.jac_all(p) / s.sg[:, :, None])[m].reshape(-1, 6); sc = np.sqrt((J * J).sum(0)); cov = np.linalg.inv((J / sc).T @ (J / sc)) / np.outer(sc, sc); return p, float(c), cov
    def jac_all(s, p):
        h = np.r_[np.full(3, 1e-5), np.full(3, 1e-9)]; return np.stack([(s.res(p + e) - s.res(p - e)) / -2 / hh for hh, e in zip(h, np.diag(h))], 2)   # d(model)/dp, arcsec
def elements(p, t0):
    mu = GM[0] + GM[1:].sum(); x = p[:3] - body(10, t0) * 0; v = p[3:]; r = np.linalg.norm(x); a = 1 / (2 / r - v @ v / mu); h = np.cross(x, v); ev = np.cross(v, h) / mu - x / r
    eps = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); he = R @ h
    return dict(a=float(a), e=float(np.linalg.norm(ev)), i=float(np.degrees(np.arccos(he[2] / np.linalg.norm(he)))), r=float(r), note='barycentric osculating, all planets as central mass')
if __name__ == '__main__':
    O = json.load(open(sys.argv[2])); s = Obs(O); st = json.load(open(sys.argv[2].replace('obs', 'start')))
    p0 = np.array(st['state']); T = st['jd']
    # bring the start state to my epoch
    p0 = solve_ivp(rhs, (T, s.t0), p0, method='DOP853', rtol=1e-12, atol=1e-14).y[:, -1]
    out = {}
    p, c2, cov = s.fit(p0); p, c2, cov = s.fit(p); r = s.res(p); z = r / s.sg
    out['all'] = dict(n=s.n, chi2=c2, dof=2 * s.n - 6, p_chi2=float(CH.sf(c2, 2 * s.n - 6)), largest_sigma=float(np.abs(z).max()), elements=elements(p, s.t0), state=list(p), residuals=[dict(image=o['image'], utc=o['utc'], dE=round(float(a), 3), dN=round(float(b), 3), sigE=round(float(a / e[0]), 2), sigN=round(float(b / e[1]), 2)) for o, (a, b), e in zip(O, r, s.sg)])
    print(json.dumps(out['all'], indent=0)[:3000]); sys.stdout.flush()
    def leave(m, name):
        q, c, cv = s.fit(p, m); r = s.res(q); J = s.jac_all(q); L = []
        for i in np.where(~m)[0]:
            Pc = J[i] @ cv @ J[i].T; w, V = np.linalg.eigh(Pc); tot = Pc + np.diag(s.sg[i] ** 2); k = float(r[i] @ np.linalg.solve(tot, r[i]))
            L.append(dict(image=O[i]['image'], dE=round(float(r[i, 0]), 3), dN=round(float(r[i, 1]), 3), miss=round(float(np.hypot(*r[i])), 3), pred_long=round(float(np.sqrt(w[1])), 3), pred_short=round(float(np.sqrt(w[0])), 3), angle_N_of_E=round(float(np.degrees(np.arctan2(V[1, 1], V[0, 1]))), 1), chi2_2dof=round(k, 2), p=float(np.exp(-k / 2)), area_3sigma_arcsec2=round(float(np.pi * 9 * np.sqrt(np.linalg.det(tot))), 2)))
        out[name] = dict(n_fit=int(m.sum()), chi2=c, dof=int(2 * m.sum() - 6), left_out=L); print(name, json.dumps(out[name])); sys.stdout.flush(); json.dump(out, open(sys.argv[3], 'w'), indent=1)
    for y in sorted(set(s.year)): leave(s.year != y, 'without_' + y)
    leave(s.year.astype(int) >= 2015, 'only_2015_to_2024')
    leave(s.year.astype(int) >= 2001, 'without_2000')
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
