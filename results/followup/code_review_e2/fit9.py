"""Review 2, claim 1: own fit (first reviewer's orb.py, N-body) of the record's four DECam positions and the TESS track."""
import json, sys, numpy as np, orb
from scipy.stats import chi2 as CH
tr = min(json.load(open('/home/user/tess-moving-objects/results/part-c/s0009_1_1_known.json'))['fwd'], key=lambda h: abs(h['x'] - 313.4))['track']
G = [(58511.1645, 154.56198, -16.49434, .15, '28Jan'), (58512.1182, 154.52103, -16.49750, .2, '29Jan a'), (58512.1189, 154.52100, -16.49742, .2, '29Jan b'), (58530.1068, 153.70530, -16.49079, .2, '16Feb')]
T = orb.tess_obs(tr, 10.); JD0 = 2458530.5
def fit(g, tess=True, dists=(12, 18, 25, 32, 45)):
    o = orb.decam_obs(g) + (T if tess else []); f = orb.Fit(o, JD0); f.best(dists); f.n = len(o); return f
def show(f, lab):
    e = orb.elements(f.X, JD0); print(lab, 'chi2 %.2f for %d numbers' % (f.chi2, 2 * f.n), 'tries', f.tries, {k: round(float(v), 3) for k, v in e.items()}, flush=True)
if __name__ == '__main__':
    f = fit(G); show(f, 'ALL4+TESS'); R, dx, dy = f.res(np.atleast_2d(f.X)); print(' resid E', dx[0].round(2), '\n resid N', dy[0].round(2))
    # spread of elements
    rng = np.random.default_rng(2); XX = rng.multivariate_normal(f.X, f.cov, 400); E = [orb.elements(x, JD0) for x in XX]
    for k in ('r', 'i', 'node', 'q', 'e'): print(' ', k, np.percentile([e[k] for e in E], [2.5, 50, 97.5]).round(2))
    print('  unbound share', np.mean([e['e'] >= 1 for e in E]))
    json.dump(dict(X=f.X.tolist(), cov=f.cov.tolist(), jd0=JD0, chi2=f.chi2), open('/root/work/rev2/fit_all.json', 'w'))
    # leave one night out
    for lab, keep, out in (('no 16Feb', G[:3], G[3:]), ('no 28Jan', G[1:], G[:1]), ('no 29Jan', [G[0], G[3]], G[1:3])):
        h = fit(keep); show(h, lab)
        for m, ra, de, sg, n in out:
            p, jd = orb.site_ctio(m); q = h.predict(jd, p)[0]; dE = (ra - q['ra']) * np.cos(np.radians(de)) * 3600; dN = (de - q['dec']) * 3600; d = np.array([dE, dN]); c2 = d @ np.linalg.solve(np.array(q['cov']) + sg**2 * np.eye(2), d)
            print('   ', n, 'observed minus predicted E %.2f N %.2f arcsec, ellipse %.2f x %.2f, chi2(2) %.2f p %.3f' % (dE, dN, q['major'], q['minor'], c2, CH.sf(c2, 2)), flush=True)
    # ground only -> TESS track
    h = fit(G, tess=False); show(h, 'DECam only'); jd = np.array([t[0] for t in T]); O = np.array([t[1] for t in T]); P = h.predict(jd, O)
    for k, q in enumerate(P): print('   TESS pt %d: track minus DECam-only orbit E %.1f N %.1f arcsec, ellipse %.1f x %.1f' % (k, (tr['ra'][k] - q['ra']) * np.cos(np.radians(q['dec'])) * 3600, (tr['dec'][k] - q['dec']) * 3600, q['major'], q['minor']))
    # TESS only -> ground places
    o = T; h = orb.Fit(o, JD0); h.best((18, 25, 32, 45)); h.n = 9; show(h, 'TESS only')
