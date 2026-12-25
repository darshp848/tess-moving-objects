"""One orbit through a TESS track and ground places: Sun and planets (DE440), light time, real sites. After survey-e code_e/nbody.py.
fit(cloud, obs, start) with obs = [(mjd_utc_mid, ra, dec, err_arcsec, site)]; where(fit, mjd, site) -> place, 1-sigma ellipse."""
import numpy as np, cloud
from search import orbit, known
ST = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-4, 1e-7]); AS = 206264.806
def starts(C, obs, k=6):
    """Members of a dense cloud nearest to the ground places."""
    p = C.p; q = 0.
    for m, ra, de, s, site in obs: r, d = C.places(m, site); c = np.cos(np.radians(de)); q = q + ((((r - ra + 180) % 360 - 180) * c)**2 + (d - de)**2)
    return p[np.argsort(q)[:k]]
def fit(C, obs, p0=None, tess=None, prior=2., it=20):
    """tess: error per TESS point (default 10 arcsec times 3 for nine correlated points: 30/sqrt(9) = 10 per axis), 0 = left out."""
    tess = 30. if tess is None else tess; g = C.m; O = known.tess(C.o['sector']); ts = g.t0 + g.dt; Tu = np.array([np.ravel(known.sky2unit(a, b)) for a, b in zip(C.o['track']['ra'], C.o['track']['dec'])]); U = [np.ravel(known.sky2unit(o[1], o[2])) for o in obs]; jd = [cloud.tdb(o[0]) for o in obs]; sites = [cloud.site_xyz(o[4], o[0]) for o in obs]
    lo, hi = min(jd + [2457000 + ts[0]]) - 5, max(jd + [2457000 + ts[-1]]) + 5; long = hi - lo > 400
    def res(P):
        S = orbit.pack(C.fr, P, np.zeros(len(P))); Q = orbit.Orbits(S['bary'], S['jd'], lo, hi, h=2. if long else 1.); R = []
        def add(u0, d, sig): e = np.cross([0, 0, 1.], u0); e /= np.linalg.norm(e); q = np.cross(u0, e); z = u0 @ d; R.append(e @ d / z / sig); R.append(q @ d / z / sig)
        for j, u, o, x in zip(jd, U, obs, sites): add(u, Q.seen(j, x)[0], o[3] / AS)
        if tess:
            for a, u in zip(ts, Tu): add(u, Q.seen(a + 2457000, O(a))[0], tess / AS)
        X, V = g.state(P); u = (V * V).sum(1) / (2 * cloud.GM / np.linalg.norm(X, axis=1)); R.append(prior * P[:, 5] * np.exp(P[:, 4]) / np.sqrt(2 * cloud.GM / np.linalg.norm(X, axis=1))); R.append(40 * np.maximum(u - .95, 0)); return np.array(R).T
    best = None
    for p in (starts(C, obs) if p0 is None else [p0]):
        p = p.copy(); lam = 1e-4
        for _ in range(it):
            r = res(np.r_[p[None], p[None] + np.diag(ST), p[None] - np.diag(ST)]); q = r[0] @ r[0]; J = ((r[1:7] - r[7:]) / 2 / ST[:, None]).T; A = J.T @ J; dp = -np.linalg.solve(A + lam * np.diag(np.diag(A)), J.T @ r[0])
            for _ in range(6):
                if -5 < (p + dp)[4] < 6 and not np.isnan(r2 := res((p + dp)[None])[0]).any() and r2 @ r2 <= q: break
                dp /= 4
            else: break
            p = p + dp; lam /= 10
            if q - r2 @ r2 < 1e-3: break
        r = res(p[None])[0]; chi = float(r @ r)
        if best is None or chi < best[0]: best = (chi, p, np.linalg.pinv(A), r)
        if best[0] < 2 * len(obs) + 4: break
    chi, p, Cv, r = best; X, V = g.state(p[None]); n = 2 * len(obs); bound = float((V[0] @ V[0]) / (2 * cloud.GM / np.linalg.norm(X[0])))
    chg = float((r[:n]**2).sum()); cht = float((r[n:-2]**2).sum())
    from scipy.stats import chi2; dof = max(n + (4 if tess else 0) - 6, 1)           # a TESS track carries four numbers here (place and speed)
    return dict(p=p, C=Cv, chi=chi, chi_ground=chg, chi_tess=cht, prob=float(chi2.sf(chi, dof)), dof=dof, res=(r[:n].reshape(-1, 2) * np.array([o[3] for o in obs])[:, None]).round(2).tolist(), el={a: round(float(v[0]), 3) for a, v in orbit.elements(X, V).items()}, bound=bound, cl=C)
def draws(f, n=400, seed=1):
    p = np.random.default_rng(seed).multivariate_normal(f['p'], f['C'], n, check_valid='ignore'); X, V = f['cl'].m.state(p); p = p[(V * V).sum(1) < 2 * cloud.GM / np.linalg.norm(X, axis=1)]; return np.r_[f['p'][None], p]
def where(f, mjds, sites, n=400):
    """[(ra, dec, sigma long, sigma short, RA array, Dec array)] at the dates."""
    P = draws(f, n); S = orbit.pack(f['cl'].fr, P, np.zeros(len(P))); jd = [cloud.tdb(m) for m in mjds]; O = orbit.Orbits(S['bary'], S['jd'], min(min(jd), S['jd'].min()) - 3, max(max(jd), S['jd'].max()) + 3); out = []
    for j, m, s in zip(jd, mjds, sites):
        ra, de = known.unit2sky(O.seen(j, cloud.site_xyz(s, m))[0]); c = np.cos(np.radians(de[0])); x = np.c_[(ra - ra[0] + 180) % 360 - 180, de - de[0]] * [c, 1] * 3600; w = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(x.T)), 0)) if len(x) > 2 else [np.nan] * 2; out.append((float(ra[0]), float(de[0]), float(w[1]), float(w[0]), ra, de))
    return out
