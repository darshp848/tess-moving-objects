"""Test 2: DECam positions against the orbit. (i) the published 2-day-arc orbit of 2026 XB1 from W84 (what it says: nothing useful);
(ii) leave one night out with my own fit (Horizons dynamics): the other nights predict the night left out."""
import numpy as np, json, orbit as O, data as D, hz
sC = np.array([27.856580728082655, 13.04383830806777, -3.2667073244810663, -0.0018391003849504621, 0.002467333678144181, 0.0014750100308238655])
jd = np.array([c[1] + 2400000.5 for c in D.C]); obs = np.array([c[2:4] for c in D.C]); sig = np.array([max(c[4], .1) for c in D.C]); out = {}
p = np.array([(r[1], r[2]) for r in hz.obs('DES=2026 XB1;', 'W84', list(jd))]); r = O.resid(p, obs)
out['published_orbit_W84'] = [dict(image=c[0], obs_minus_pred_E_arcsec=round(float(a), 0), obs_minus_pred_N_arcsec=round(float(b), 0), deg=round(float(np.hypot(a, b)) / 3600, 2)) for c, (a, b) in zip(D.C, r)]
print('published orbit (JPL, 8 obs, 2 days) from W84, observed minus predicted:'); [print('  ', x) for x in out['published_orbit_W84']]
nights = {'2015-12-27': [0], '2017-09-18': [1], '2017-10-30': [2, 3], '2018-10-19': [4], '2018-11-30': [5, 6]}; out['leave_one_night_out'] = {}
for n, idx in nights.items():
    use = [i for i in range(7) if i not in idx]; st, cov, rr, chi2 = O.fit(sC, [('W84', list(jd[use]))], obs[use], sig[use], iters=2, log=lambda *a: None)
    p0, J = O.jac(st, [('W84', list(jd[idx]))]); d = O.resid(p0, obs[idx]); rows = []
    for j, i in enumerate(idx):
        cv = J[2 * j:2 * j + 2] @ cov @ J[2 * j:2 * j + 2].T; ev = np.sqrt(np.linalg.eigvalsh(cv)); c2 = float(d[j] @ np.linalg.inv(cv + np.eye(2) * sig[i]**2) @ d[j])
        rows.append(dict(image=D.C[i][0], obs_minus_pred_E=round(float(d[j, 0]), 2), obs_minus_pred_N=round(float(d[j, 1]), 2), pred_sd_major=round(float(ev[1]), 2), pred_sd_minor=round(float(ev[0]), 2), chi2_2dof=round(c2, 2)))
    out['leave_one_night_out'][n] = dict(fit_chi2=round(chi2, 2), fit_numbers=2 * len(use), rows=rows); print(n, 'fit chi2 %.2f for %d numbers' % (chi2, 2 * len(use)), rows, flush=True)
json.dump(out, open('t2_decam.json', 'w'), indent=1)
