"""Conditional check: does the faint DECam source of 23 May 2018 fit the two-sector orbit, and what would the orbit be with it. NOT part of the verdict: the source is not established."""
import json, numpy as np, orb
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2d
d11 = orb.load_normal(11); d37 = orb.load_normal(37); f2 = json.load(open('fit2.json')); t0 = f2['t0']; obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
o4 = json.load(open('step5_decam4.json'))['target']
td = o4['mjd'] + 2400000.5 - 2457000 + 69.184 / 86400; rad, decd = o4['ra'], o4['dec']; sig = 0.6  # arcsec: centroid, grid step 0.26, geocentre instead of the telescope (0.5)
P = orb.Prop(t0, td - 2, d37['t'].max() + 1, h=4.0)
obsd = orb.earth(np.array([td]))
def res(par, with_d=True):
    par = np.atleast_2d(par); P.run(orb.state_from(par, t0, obs0))
    r1, _, _ = orb.resid(P, d11); r2, _, _ = orb.resid(P, d37); r = np.concatenate([r1, r2], axis=0)[:, 0, :].ravel()
    ra, dec, _, _ = P.observe(np.array([td]), obsd)
    rd = np.array([(ra[0, 0] - rad) * np.cos(np.radians(decd)) * 3600, (dec[0, 0] - decd) * 3600]) / sig
    return np.r_[r, rd] if with_d else r, rd
r0, rd0 = res(f2['par']); print('two-sector best orbit: DECam source residual arcsec', rd0 * sig)
o = least_squares(lambda u: res(u)[0], f2['par'], x_scale=[1e-3, 1e-3, 1e-4, 1e-4, 1.0, 1e-3], method='trf', xtol=1e-14, ftol=1e-14)
c = 2 * o.cost; nd = len(o.fun) - 6; cov = np.linalg.inv(o.jac.T @ o.jac)
print('three-epoch fit chi2', c, 'dof', nd, 'p', chi2d.sf(c, nd), '(two-sector chi2 was', f2['chi2'], ')')
rng = np.random.default_rng(5); X = o.x + rng.standard_normal((4000, 6)) @ np.linalg.cholesky(cov).T
st = orb.state_from(X, t0, obs0); eh = orb.elements(st, t0); eb = orb.elements(st, t0, helio=False)
out = dict(chi2=float(c), dof=int(nd), p=float(chi2d.sf(c, nd)), resid_two_sector_arcsec=(rd0 * sig).tolist(), par=o.x.tolist(), e=[float(eh['e'].mean()), float(eh['e'].std())], q=[float(eh['q'].mean()), float(eh['q'].std())], i=[float(eh['i'].mean()), float(eh['i'].std())],
           inv_a_helio=[float(eh['inv_a'].mean()), float(eh['inv_a'].std())], inv_a_bary=[float(eb['inv_a'].mean()), float(eb['inv_a'].std())])
print(json.dumps(out)); json.dump(out, open('fit3_conditional.json', 'w'), indent=1); np.save(orb.D + 'samples_three.npy', X)
