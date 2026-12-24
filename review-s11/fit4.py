"""Conditional: TESS (15 places) + faint source of 23 May 2018 + faint source of 15 Feb 2019. Not part of the verdict."""
import json, numpy as np, orb
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2d
d11 = orb.load_normal(11); d37 = orb.load_normal(37); f2 = json.load(open('fit2.json')); t0 = f2['t0']; obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
o4 = json.load(open('step5_decam4.json'))['target']; fb = json.load(open('step5_feb2019_check.json'))['region_three_epoch']
G = [(o4['mjd'], o4['ra'], o4['dec'], 0.6), (58529.320992 + 45 / 86400, fb['ra'], fb['dec'], 0.6)]
tg = np.array([g[0] for g in G]) + 2400000.5 - 2457000 + 69.184 / 86400; og = orb.earth(tg)
P = orb.Prop(t0, tg.min() - 2, d37['t'].max() + 1, h=4.0)
def res(par, use=(True, True)):
    P.run(orb.state_from(np.atleast_2d(par), t0, obs0)); r1, _, _ = orb.resid(P, d11); r2, _, _ = orb.resid(P, d37); r = np.concatenate([r1, r2], axis=0)[:, 0, :].ravel()
    ra, dec, _, _ = P.observe(tg, og); rg = []
    for k, g in enumerate(G):
        v = [(ra[k, 0] - g[1]) * np.cos(np.radians(g[2])) * 3600 / g[3], (dec[k, 0] - g[2]) * 3600 / g[3]]
        if use[k]: rg += v
    return np.r_[r, rg]
xs = [1e-3, 1e-3, 1e-4, 1e-4, 1.0, 1e-3]; out = {}
for name, use in (('tess+may', (True, False)), ('tess+may+feb', (True, True)), ('tess+feb', (False, True))):
    o = least_squares(lambda u: res(u, use), f2['par'], x_scale=xs, method='trf', xtol=1e-14, ftol=1e-14); c = 2 * o.cost; nd = len(o.fun) - 6
    cov = np.linalg.inv(o.jac.T @ o.jac); rng = np.random.default_rng(5); X = o.x + rng.standard_normal((4000, 6)) @ np.linalg.cholesky(cov).T
    st = orb.state_from(X, t0, obs0); eh = orb.elements(st, t0); eb = orb.elements(st, t0, helio=False)
    full = res(o.x, (True, True)); pred = full[-4:] * 0.6
    out[name] = dict(chi2=float(c), dof=int(nd), p=float(chi2d.sf(c, nd)), e=[float(eh['e'].mean()), float(eh['e'].std())], q=[float(eh['q'].mean()), float(eh['q'].std())], inv_a_bary=[float(eb['inv_a'].mean()), float(eb['inv_a'].std())], resid_may_arcsec=pred[:2].tolist(), resid_feb_arcsec=pred[2:].tolist())
    print(name, json.dumps(out[name]))
json.dump(out, open('fit4_conditional.json', 'w'), indent=1)
