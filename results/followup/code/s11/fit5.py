"""Orbit with all epochs: TESS S11, S37, DECam 23 May 2018, (15 Feb 2019), and the 2026 places of the joint test."""
import sys; sys.path.insert(0, 'results/followup/code/s11')
import json, numpy as np, third_predict as T
from search import known, orbit
for s, c, k, t, x, y in ((100, 1, 2, 4087.13, 1059.0, 219.5), (101, 1, 4, 4113.86, 1909.99, 930.75)):
    w = known.wcs_of(known.field(s, c, k)); ra, de = [float(v) for v in w.all_pix2world([[x, y]], 0)[0]]; O = known.tess(s); n = known.sky2unit(ra, de).ravel(); ts = t - O(t) @ n / T.C; T.obs.append((ts + 2457000, O(ts), ra, de, 10.5, 10.5)); print('S', s, 'BTJD', t, 'RA', round(ra, 5), 'Dec', round(de, 5))
import search.orbit as so
def resid(B, use):
    O = orbit.Orbits(B, np.full(len(B), T.J['epoch_jd_tdb']), 2458240, 2461200, h=4.); out = []
    for jd, ob, ra, de, ea, ed in [T.obs[k] for k in use]: a, d = known.unit2sky(O.seen(jd, ob)[0]); out += [((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / ea, (d - de) * 3600 / ed]
    return np.array(out).T
T.resid = resid; res = {}
for name, use in (('TESS and 23 May 2018', list(range(16))), ('and 2026', [*range(16), 17, 18]), ('and 2026 and 15 Feb 2019', list(range(19))), ('TESS only with 2026', [*range(15), 17, 18])):
    x, cov, c2 = T.fit(use); X = np.vstack([x, np.random.default_rng(1).multivariate_normal(x, cov, 1999)]); h = known.sun_state(T.J['epoch_jd_tdb']); el = orbit.elements(X[:, :3] - h[0][0], X[:, 3:] - h[1][0]); ia = 1 / el['a']; r = np.linalg.norm(X[:, :3], axis=1); GMb = known.GMS * 1.0013418; ib = 2 / r - (X[:, 3:]**2).sum(1) / GMb
    R = resid(np.vstack([x, x]), range(len(T.obs)))[0].reshape(-1, 2); q = {k: [round(float(v[0]), 5), round(float(v.std()), 5)] for k, v in dict(el, inv_a_helio=ia, inv_a_bary=ib).items() if k not in ('a',)}
    res[name] = dict(chi2=c2, dof=2 * len(use) - 6, **q, state=x.tolist(), cov=cov.tolist(), resid_arcsec_May_Feb_S100_S101=[[round(float(v), 2) for v in R[i] * np.array(T.obs[i][4:])] for i in (15, 16, 17, 18)]); print(name, json.dumps({k: v for k, v in res[name].items() if k not in ('state', 'cov')}))
json.dump(res, open('results/followup/s11_all_epochs_orbit.json', 'w'), indent=1)
