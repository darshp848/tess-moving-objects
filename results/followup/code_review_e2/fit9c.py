"""Claim 1: eight DECam positions on six nights, 12 March 2018 to 1 February 2020."""
import json, numpy as np, orb, fit9
from scipy.stats import chi2 as CH
S = .15; P = [(58189.25395, 155.10437, -13.68709, S, 'Mar18 r1'), (58189.27047, 155.10368, -13.68705, S, 'Mar18 r2'), (58509.33988, 154.63947, -16.48724, S, '26Jan19 z'), (58511.16452, 154.56198, -16.49431, S, '28Jan19 r'), (58512.11819, 154.52100, -16.49745, S, '29Jan19 r a'), (58512.11887, 154.52097, -16.49743, S, '29Jan19 r b'), (58530.10680, 153.70530, -16.49081, S, '16Feb19 i'), (58880.35836, 151.72482, -19.26094, S, '1Feb20 g')]
JD0 = fit9.JD0; T = fit9.T; tr = fit9.tr
for lab, tess in (('DECam only (8)', False), ('8 + TESS', True)):
    g = fit9.fit(P, tess=tess); e = orb.elements(g.X, JD0); E = [orb.elements(x, JD0) for x in np.random.default_rng(2).multivariate_normal(g.X, g.cov, 400)]
    print(lab, 'chi2 %.2f for %d numbers, p %.3f;' % (g.chi2, 2 * g.n, CH.sf(g.chi2, 2 * g.n - 6)), '; '.join('%s %.4f +- %.4f' % (k, e[k], np.std([q[k] for q in E])) for k in ('a', 'e', 'q', 'i', 'node', 'peri', 'r')), flush=True)
    if not tess:
        R, dx, dy = g.res(np.atleast_2d(g.X)); print('  resid E', dx[0].round(2), ' N', dy[0].round(2)); jd = np.array([t[0] for t in T]); O = np.array([t[1] for t in T]); Q = g.predict(jd, O)
        print('  TESS track minus orbit (E, N):', [(round(float((tr['ra'][k] - q['ra']) * np.cos(np.radians(q['dec'])) * 3600), 1), round(float((tr['dec'][k] - q['dec']) * 3600), 1)) for k, q in enumerate(Q)])
        json.dump(dict(X=g.X.tolist(), cov=g.cov.tolist(), jd0=JD0, el=e), open('/root/work/rev2/fit_all8.json', 'w')); print('  state (barycentric ICRF, au, au/day, JD %.1f TDB):' % JD0, [float('%.10g' % v) for v in g.X])
        for lab2, m in (('2021-02-24', 59269.98), ('2026-12-25', 61399.0)):
            p, jd2 = orb.geo(m); q = g.predict(jd2, p, n=400)[0]; print('  geocentre', lab2, 'RA %.4f Dec %.4f, 1 sigma %.1f x %.1f arcsec, %.2f au' % (q['ra'], q['dec'], q['major'], q['minor'], q['r']))
