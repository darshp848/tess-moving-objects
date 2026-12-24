"""Joint N-body fit of two TESS tracks (12 arcsec per path point), with or without ground positions. Starts from many orbits of the first cloud."""
import sys, json, pickle, numpy as np, cloud as c, link_ground as l, nbody
from search import known, orbit
ST = nbody.ST
def T(name, x, s): t, h = c.track(name, x); O = known.tess(s); u = np.array([known.sky2unit(a, b) for a, b in zip(t['ra'], t['dec'])]); b = np.array(t['btjd']); n = u[4] / np.linalg.norm(u[4]); return b - O(b) @ n / orbit.C, u, O
class J:
    def __init__(s, k, tracks, obs=(), sig=c.SIG):
        n, x, se = l.ALL[k]; t, h = c.track(n, x); g = s.g = c.M(se, t); s.fr = {a: getattr(g, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}; s.D = []
        for ts, u, O in [T(n, x, se)] + list(tracks): s.D += [(2457000 + a, O(a), v, sig / 206264.806) for a, v in zip(ts, u)]
        s.nt = len(s.D); s.D += [(nbody.tdb(o[0]), nbody.place_of(o)(nbody.tdb(o[0])), known.sky2unit(o[1], o[2]), o[3] / 206264.806) for o in obs]; jd = [d[0] for d in s.D]; s.lo, s.hi = min(jd) - 5, max(jd) + 5
    def res(s, P):
        S = orbit.pack(s.fr, P, np.zeros(len(P))); Q = orbit.Orbits(S['bary'], S['jd'], s.lo, s.hi, h=2.); R = []
        for j, o, u, a in s.D:
            e = np.cross([0, 0, 1.], u); e /= np.linalg.norm(e); q = np.cross(u, e); d = Q.seen(j, o)[0]; z = np.maximum(u @ d, .05); R += [e @ d / z / a, q @ d / z / a]
        X, V = s.g.state(P); b = (V * V).sum(1) * np.linalg.norm(X, axis=1) / (2 * l.GM); R += [.5 * P[:, 5] * np.exp(P[:, 4]) / np.sqrt(2 * l.GM / np.linalg.norm(X, axis=1)), 100 * np.maximum(b - .98, 0)]; return np.array(R).T
    def fit(s, p, it=25):
        lam = 1e-3; r = s.res(p[None])[0]; q = r @ r
        for _ in range(it):
            R = s.res(np.r_[p[None] + np.diag(ST), p[None] - np.diag(ST)]); A_ = ((R[:6] - R[6:]) / 2 / ST[:, None]).T; A = A_.T @ A_; g = A_.T @ r; ok = False
            for _ in range(7):
                dp = -np.linalg.solve(A + lam * np.diag(np.diag(A)), g); dp[4] = np.clip(dp[4], -.3, .3); r2 = s.res((p + dp)[None])[0]; q2 = r2 @ r2
                if np.isfinite(q2) and q2 < q: ok = True; break
                lam *= 8
            if not ok: break
            d = q - q2; p, r, q, lam = p + dp, r2, q2, lam / 8
            if d < 1e-3: break
        return dict(p=p, chi=float(q), r=r, C=np.linalg.inv(A), g=s.g, fr=s.fr, el={a: float(v[0]) for a, v in orbit.elements(*s.g.state(p[None])).items()})
    def best(s, S, n=6, near=1):
        """Start from the cloud members that come nearest to all data."""
        R = s.res(S['p']); c0 = (R * R).sum(1); F = [s.fit(S['p'][i]) for i in c0.argsort()[:n]]; return min(F, key=lambda f: f['chi']), sorted(round(f['chi'], 1) for f in F)
def show(f, m, t=''):
    X = orbit.elements(*f['g'].state(nbody.draws(f))); r = f['r'][:2 * m.nt].reshape(-1, 2) * c.SIG; g = f['r'][2 * m.nt:-2].reshape(-1, 2); print(t, 'chi2 %.2f (TESS part %.2f)' % (f['chi'], (f['r'][:2 * m.nt]**2).sum())); print('   ', {a: '%.3f (%.3f, %.3f)' % (v, *np.percentile(X[a], [16, 84])) for a, v in f['el'].items()})
    for i in range(0, m.nt, 9): print('    TESS track', i // 9 + 1, 'residuals E,N arcsec', r[i:i + 9:2].round(1).tolist())
    if len(g): print('    ground residuals in sigma', g.round(2).tolist())
