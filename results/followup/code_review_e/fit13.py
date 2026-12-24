import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import orb
P = json.load(open('/home/user/tess-moving-objects/results/followup/e_positions.json'))
PK = {'p1': 868.5, 'p2': 994.7, 'p3': 1527.8}; out = {}
for k in sys.argv[1:]:
    tr = orb.track('s0013_1_3_slow', PK[k]); T = orb.tess_obs(tr); G = orb.decam_obs(P[k]); jd0 = 2458668.5
    f = orb.Fit(G, jd0); f.best(); el = orb.elements(f.X, jd0); print(k, 'ground only chi2 %.2f' % f.chi2, f.tries, {a: round(float(b), 4) for a, b in el.items()}, flush=True)
    R, dx, dy = f.res(np.atleast_2d(f.X)); print('  resid E', np.round(dx[0], 2), 'N', np.round(dy[0], 2))
    # element errors
    rng = np.random.default_rng(0); S = rng.multivariate_normal(f.X, f.cov, 300); E = [orb.elements(s, jd0) for s in S]; print('  sigma', {a: round(float(np.std([e[a] for e in E])), 4) for a in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')})
    # TESS track against ground-only orbit
    ft = orb.Fit(T, jd0); ft.lo = f.lo; ft.hi = f.hi; _, tx, ty = ft.res(np.atleast_2d(f.X)); print('  TESS minus ground orbit: E', np.round(-tx[0], 1), 'N', np.round(-ty[0], 1), 'max %.1f"' % np.hypot(tx[0], ty[0]).max(), 'mean E %.1f N %.1f' % (-tx[0].mean(), -ty[0].mean()))
    fj = orb.Fit(G + T, jd0); fj.solve(f.X); ej = orb.elements(fj.X, jd0); print('  joint chi2 %.2f' % fj.chi2, {a: round(float(b), 4) for a, b in ej.items()})
    # leave one night out
    nights = sorted({int(r[0] + 0.5) for r in P[k]})
    if len(nights) > 3:
        for n in nights:
            keep = [r for r in P[k] if int(r[0] + 0.5) != n]; left = [r for r in P[k] if int(r[0] + 0.5) == n]; g = orb.Fit(orb.decam_obs(keep) + T, jd0); g.solve(f.X); L = orb.decam_obs(left); pr = g.predict(np.array([o[0] for o in L]), np.array([o[1] for o in L]))
            for o, p, r in zip(L, pr, left): print('  leave out %s: off E %.2f N %.2f, error %.2f x %.2f' % (r[4], (o[2] - p['ra']) * np.cos(np.radians(o[3])) * 3600, (o[3] - p['dec']) * 3600, p['major'], p['minor']))
    out[k] = dict(X=f.X.tolist(), cov=f.cov.tolist(), jd0=jd0, chi2=f.chi2, el=el, Xj=fj.X.tolist(), covj=fj.cov.tolist())
    json.dump(out, open('/root/work/rev/fit13_%s.json' % k, 'w'))
