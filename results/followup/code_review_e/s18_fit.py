"""Claim 5 (a): my own orbit from my DECam positions of 2018 (three nights) + the TESS track of Sector 18, no ZTF. Then: compare with the record's ZTF orbit, predict 2014-08-13, test the record's 2014 source."""
import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import orb
name = sys.argv[1]; D = json.load(open('/root/work/rev/s18_decam_mine.json')); d18 = [r for r in D if not r[4].startswith('14')]; d14 = [r for r in D if r[4].startswith('14')]
T = orb.tess_obs(orb.track(name, 867.1)); G = orb.decam_obs(d18); s = json.load(open('/root/work/rev/s18_state.json')); X0 = np.array(s['X']); jd0 = s['jd0']
print('record ZTF orbit:', {k: round(float(v), 4) for k, v in orb.elements(X0, jd0).items()})
fz = orb.Fit(G, jd0); R, dx, dy = fz.res(np.atleast_2d(X0)); print('my 2018 DECam positions minus the record ZTF orbit: E', np.round(-dx[0], 2), 'N', np.round(-dy[0], 2))
ft = orb.Fit(T, jd0); R, dx, dy = ft.res(np.atleast_2d(X0)); print('TESS track minus the record ZTF orbit: E', np.round(-dx[0], 1), 'N', np.round(-dy[0], 1), 'max %.1f' % np.hypot(dx[0], dy[0]).max())
f = orb.Fit(G + T, jd0); f.best(dists=(28, 35, 45, 60)); el = orb.elements(f.X, jd0); print('my fit, DECam 2018 + TESS, fresh starts:', f.tries, {k: round(float(v), 4) for k, v in el.items()})
S = np.random.default_rng(0).multivariate_normal(f.X, f.cov, 300); E = [orb.elements(q, jd0) for q in S]; print('  sigma', {a: round(float(np.std([e[a] for e in E])), 4) for a in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')})
if d14:
    L = orb.decam_obs(d14)
    for lab, ff in (('DECam 2018 + TESS (mine)', f),):
        pr = ff.predict(np.array([L[0][0]]), np.array([L[0][1]]))[0]; dE = (L[0][2] - pr['ra']) * np.cos(np.radians(L[0][3])) * 3600; dN = (L[0][3] - pr['dec']) * 3600; C = np.array(pr['cov']) + 0.09 * np.eye(2); chi = float(np.array([dE, dN]) @ np.linalg.inv(C) @ np.array([dE, dN]))
        print('2014-08-13 from %s: predicted %.5f %.5f, 1 sigma %.1f x %.1f arcsec PA %.0f; 2014 source minus predicted E %.2f N %.2f; chi2 %.2f (95%%: 5.99, 99.7%%: 11.8)' % (lab, pr['ra'], pr['dec'], pr['major'], pr['minor'], pr['pa'], dE, dN, chi))
    fz = orb.Fit(L, jd0); fz.lo = min(fz.lo, f.lo); fz.hi = max(fz.hi, f.hi); R, dx, dy = fz.res(np.atleast_2d(X0)); print('2014 source minus the record ZTF orbit (my integrator): E %.2f N %.2f' % (-dx[0][0], -dy[0][0]))
    fj = orb.Fit(G + T + L, jd0); fj.solve(f.X); print('joint fit with the 2014 source: chi2 %.2f (without: %.2f)' % (fj.chi2, f.chi2), {k: round(float(v), 4) for k, v in orb.elements(fj.X, jd0).items()}); S = np.random.default_rng(0).multivariate_normal(fj.X, fj.cov, 300); E = [orb.elements(q, jd0) for q in S]; print('  sigma', {a: round(float(np.std([e[a] for e in E])), 4) for a in ('a', 'e', 'i', 'q', 'node', 'peri')})
    R, dx, dy = fj.res(np.atleast_2d(fj.X)); print('  residuals E', np.round(dx[0][:len(G)], 2), np.round(dx[0][-1], 2), 'N', np.round(dy[0][:len(G)], 2), np.round(dy[0][-1], 2))
    json.dump(dict(X=fj.X.tolist(), jd0=jd0), open('/root/work/rev/s18_myorbit.json', 'w'))
