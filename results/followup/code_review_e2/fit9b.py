"""Claim 1: fit of my own seven DECam positions (2018 and 2019) and the TESS track."""
import json, numpy as np, orb, fit9
from scipy.stats import chi2 as CH
S = .15; N19 = [(58509.33988, 154.63947, -16.48724, S, '26Jan z'), (58511.16452, 154.56198, -16.49431, S, '28Jan r'), (58512.11819, 154.52100, -16.49745, S, '29Jan r a'), (58512.11887, 154.52097, -16.49743, S, '29Jan r b'), (58530.10680, 153.70530, -16.49081, S, '16Feb i')]
N18 = [(58189.25395, 155.10437, -13.68709, S, 'Mar18 r1'), (58189.27047, 155.10368, -13.68705, S, 'Mar18 r2')]
T = fit9.T; tr = fit9.tr; JD0 = fit9.JD0
def el(f, lab, n=400):
    e = orb.elements(f.X, JD0); XX = np.random.default_rng(2).multivariate_normal(f.X, f.cov, n); E = [orb.elements(x, JD0) for x in XX]
    print(lab, 'chi2 %.2f for %d numbers, p %.3f' % (f.chi2, 2 * f.n, CH.sf(f.chi2, 2 * f.n - 6)), '; '.join('%s %.4f +- %.4f' % (k, e[k], np.std([q[k] for q in E])) for k in ('a', 'e', 'q', 'i', 'node', 'peri', 'r')), 'unbound share %.3f' % np.mean([q['e'] >= 1 for q in E]), flush=True); return e
f = fit9.fit(N19); el(f, '2019 only (5) + TESS')
for m, ra, de, sg, n in N18:
    p, jd = orb.site_ctio(m); q = f.predict(jd, p, n=600)[0]; d = np.array([(ra - q['ra']) * np.cos(np.radians(de)) * 3600, (de - q['dec']) * 3600]); c2 = d @ np.linalg.solve(np.array(q['cov']) + sg**2 * np.eye(2), d)
    print('   ', n, 'observed minus predicted E %.1f N %.1f arcsec, ellipse %.1f x %.1f PA %.0f, chi2(2) %.2f p %.3f' % (d[0], d[1], q['major'], q['minor'], q['pa'], c2, CH.sf(c2, 2)), flush=True)
g = fit9.fit(N19 + N18); e = el(g, 'ALL 7 + TESS'); R, dx, dy = g.res(np.atleast_2d(g.X)); print('  resid E', dx[0].round(2), '\n  resid N', dy[0].round(2), flush=True)
json.dump(dict(X=g.X.tolist(), cov=g.cov.tolist(), jd0=JD0, chi2=g.chi2, el=e), open('/root/work/rev2/fit_all.json', 'w'))
h = fit9.fit(N19 + N18, tess=False); el(h, 'DECam only (7)'); jd = np.array([t[0] for t in T]); O = np.array([t[1] for t in T]); P = h.predict(jd, O)
print('  TESS track minus DECam-only orbit, arcsec (E, N):', [(round((tr['ra'][k] - q['ra']) * np.cos(np.radians(q['dec'])) * 3600, 1), round((tr['dec'][k] - q['dec']) * 3600, 1)) for k, q in enumerate(P)], 'ellipse of the orbit at mid-track %.2f x %.2f' % (P[4]['major'], P[4]['minor']))
# places for later use
for lab, m in (('2021-02-24 (S35 mid)', 59269.98), ('2026-12-25', 61399.0)):
    p, jd = orb.geo(m); q = g.predict(jd, p, n=400)[0]; print('  geocentre', lab, 'RA %.4f Dec %.4f, 1 sigma %.1f x %.1f arcsec, distance %.2f au' % (q['ra'], q['dec'], q['major'], q['minor'], q['r']))
