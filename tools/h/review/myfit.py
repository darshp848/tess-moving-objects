# Reviewer's own fit: barycentric two-body (Sun+planets as one mass), light time, TESS position from tools/c/ephem.py (table only).
import sys, pickle, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import chi2 as CH
import ephem
GM = 0.01720209895**2 * 1.0013418; C = 173.144632674; AS = 206264.806
T = pickle.load(open(sys.argv[1], 'rb')); names = ['S13', 'S27', 'S67', 'S10', 'S37']
def unit(ra, dec): ra, dec = np.radians(ra), np.radians(dec); return np.array([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
def frame(ra, dec):
    r, d = np.radians(ra), np.radians(dec); return np.array([[-np.sin(r), np.cos(r), 0], [-np.sin(d)*np.cos(r), -np.sin(d)*np.sin(r), np.cos(d)], unit(ra, dec)])
class Tr:
    def __init__(s, t):
        L = t['line']; s.t = np.linspace(L['start'], L['stop'], 31); s.obs = ephem.tess(s.t); s.f = frame(L['ra'], L['dec']); s.rate = np.array([L['rate_ra'], L['rate_dec']]); s.sp, s.sr = L['sigma_pos'], L['sigma_rate']; s.tm = s.t.mean()
def dirs(state, t0, tr):
    ts = np.concatenate([q.t for q in tr]); lo, hi = min(ts.min(), t0) - 1, max(ts.max(), t0) + 1
    f = lambda t, y: np.r_[y[3:], -GM * y[:3] / np.linalg.norm(y[:3])**3]; sols = []
    if hi > t0: sols.append(solve_ivp(f, (t0, hi), state, rtol=1e-11, atol=1e-13, dense_output=True, method='DOP853').sol)
    if lo < t0: sols.append(solve_ivp(f, (t0, lo), state, rtol=1e-11, atol=1e-13, dense_output=True, method='DOP853').sol)
    def pos(t): return np.where(t >= t0, sols[0](t)[:3] if hi > t0 else 0, sols[-1](t)[:3] if lo < t0 else 0).T
    out = []
    for q in tr:
        lt = np.zeros(len(q.t))
        for _ in range(3): d = pos(q.t - lt) - q.obs; lt = np.linalg.norm(d, axis=1) / C
        out.append(d / np.linalg.norm(d, axis=1)[:, None])
    return out
def lines(state, t0, tr):
    o = []
    for q, u in zip(tr, dirs(state, t0, tr)):
        xy = np.stack([u @ q.f[0], u @ q.f[1]], 1) / (u @ q.f[2])[:, None] * AS; k = np.polyfit(q.t - q.tm, xy, 1); o.append((k[1], k[0]))   # offset arcsec at mid, rate arcsec/day
    return o
def resid(state, t0, tr): return np.concatenate([np.r_[p / q.sp, (r - q.rate) / q.sr] for q, (p, r) in zip(tr, lines(state, t0, tr))])
def fit(tr):
    q0 = tr[0]; t0 = q0.tm; o0 = ephem.tess([t0])[0]; best = None
    for rho in (15, 20, 25, 30, 36, 45, 60, 80):
        x = o0 + rho * q0.f[2]; vt = rho * (q0.rate[0] * q0.f[0] + q0.rate[1] * q0.f[1]) / AS
        # remove observer reflex roughly: object's own velocity ~ circular scale; start from zero and let it move
        for v0 in (vt * 0, vt):
            try: r = least_squares(resid, np.r_[x, v0], args=(t0, tr), x_scale=np.r_[[1.]*3, [1e-3]*3], xtol=1e-14, ftol=1e-14, max_nfev=300)
            except Exception as e: continue
            if best is None or r.cost < best.cost: best = r
    return best, t0
def elems(s):
    x, v = s[:3], s[3:]; r = np.linalg.norm(x); h = np.cross(x, v); E = v @ v / 2 - GM / r; a = -GM / (2 * E); e = np.linalg.norm(np.cross(v, h) / GM - x / r)
    eps = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); he = R @ h; i = np.degrees(np.arccos(he[2] / np.linalg.norm(he))); node = np.degrees(np.arctan2(he[0], -he[1])) % 360
    return dict(r=round(r, 2), a=round(a, 1), e=round(e, 3), i=round(i, 2), node=round(node, 2), q=round(a * (1 - e), 1))
def report(lab, idx, pred=None, nsamp=200):
    tr = [Tr(T[i]) for i in idx]; b, t0 = fit(tr); c2 = 2 * b.cost; dof = 4 * len(tr) - 6
    print(f'{lab}: chi2 {c2:.2f} dof {dof} prob {CH.sf(c2, dof) if dof else float("nan"):.3f} bary elements {elems(b.x)}'); 
    for i, q, (p, r) in zip(idx, tr, lines(b.x, t0, tr)): print(f'   {names[i]} resid pos {p.round(1)} arcsec, rate {(r - q.rate).round(2)} arcsec/day')
    if pred is not None:
        q = Tr(T[pred]); (p, r), = lines(b.x, t0, [q]); print(f'   prediction for {names[pred]} from this fit alone: obs-minus-pred pos {(-p).round(0)} arcsec = {(-p / 21).round(1)} px (E,N); pred rate {r.round(2)} obs rate {q.rate.round(2)} arcsec/day')
        J = b.jac; cov = np.linalg.pinv(J.T @ J); rng = np.random.default_rng(1); P = []; 
        for z in rng.multivariate_normal(np.zeros(6), cov, nsamp):
            s = b.x + z
            if elems(s)['a'] < 0: continue
            (pp, rr), = lines(s, t0, [q]); P.append(np.r_[pp, rr])
        P = np.array(P); lo, hi = np.percentile(P, [2.5, 97.5], axis=0); print(f'   {len(P)} bound samples: 95% pred pos offset E {lo[0]:.0f}..{hi[0]:.0f} N {lo[1]:.0f}..{hi[1]:.0f} arcsec (0 = observed peak); rate E {lo[2]:.1f}..{hi[2]:.1f} N {lo[3]:.1f}..{hi[3]:.1f}')
    return b, t0
if __name__ == '__main__' and sys.argv[2] == 'p2':
    report('S13+S27', [0, 1], pred=2); report('S13+S67', [0, 2], pred=1); report('S27+S67', [1, 2], pred=0); report('all three', [0, 1, 2])
elif __name__ == '__main__':
    report('S10+S37', [3, 4])
