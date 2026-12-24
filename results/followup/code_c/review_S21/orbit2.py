"""Step 3b: (a) orbit from the five clean Bok places only (2016-2018), then asked for the 2026 tracklet C1M26KP, 8 years later; (b) TESS place at mid-time without the line fit."""
import json, numpy as np, eph, orbit
from scipy.optimize import least_squares
J = json.load(open('/home/user/tess-moving-objects/results/followup/s0021_1334_1213_orbit.json')); ep = J['epoch']; s0 = np.array(J['state'])
O = orbit.obs('clean5'); T = orbit.tracklet()
f = least_squares(orbit.resid, s0 * (1 + np.array([.004, -.004, .004, .01, -.01, .01])), args=(O, ep), x_scale=[1, 1, 1, 1e-4, 1e-4, 1e-4], diff_step=1e-7, xtol=1e-14, ftol=1e-12)
cov = np.linalg.inv(f.jac.T @ f.jac); rng = np.random.default_rng(3)
r = orbit.resid(f.x, T, ep) * 0.2; Q = np.array([orbit.resid(x, T, ep) * 0.2 for x in rng.multivariate_normal(f.x, cov, 60)])
out = dict(n=len(O), chi2=float((f.fun ** 2).sum()), elements=orbit.elements(f.x), tracklet_pred_minus_obs_arcsec=[[round(float(a), 2), round(float(b), 2)] for a, b in zip(r[0::2], r[1::2])],
           tracklet_pred_sd_arcsec=[float(Q[:, 0].std()), float(Q[:, 1].std())], E=[orbit.elements(x) for x in rng.multivariate_normal(f.x, cov, 200)])
E = out.pop('E'); out['sigma_elements'] = {k: float(np.std([e[k] for e in E])) for k in 'aei'}
Tg = np.load('/home/user/tess-moving-objects/work/linkcache/tess_geo.npy'); tm = (2458870.5002 + 2458897.7295) / 2; A = json.load(open('/home/user/work/fu_review2/orbit_all.json'))
o = eph.Orbit(np.array(A['state']), ep, ep - 30, ep + 30); g = np.array([np.interp(tm, Tg[:, 0], Tg[:, k]) for k in (1, 2, 3)])
p = eph.place_from(o, tm, eph.earth(tm) + g); pg = eph.place_from(o, tm, eph.earth(tm))
out['tess_point_at_midtime'] = dict(ra=p[0], dec=p[1], measured_minus_pred_east=(151.13730 - p[0]) * np.cos(np.radians(36.576)) * 3600, measured_minus_pred_north=(36.57590 - p[1]) * 3600,
                                    geocentre_minus_tess_arcsec=[(pg[0] - p[0]) * np.cos(np.radians(36.576)) * 3600, (pg[1] - p[1]) * 3600])
json.dump(out, open('/home/user/work/fu_review2/orbit_clean5.json', 'w'), indent=1); print(json.dumps(out, indent=1))
