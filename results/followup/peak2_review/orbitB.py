import json, numpy as np, orb, fit, time
S = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_years.json'))['all']
stA = np.array(S['barycentric_icrf_state']); t0 = S['epoch_jd_tdb']
fA = orb.integrate(stA, t0, fit.T1, fit.T2)
# pseudo-points from the claimed orbit, ZTF seasons 2018-2024 (Aug to Mar), every 30 days, sigma 0.3"
jd = np.array([t for t in np.arange(2458340., 2460700., 30.) if ((t - 2458340.) % 365.25) < 230])
ra, de, _ = orb.radec(fA, jd, 'I41'); P = dict(jd=jd, ra=ra, dec=de, site=['I41'] * len(jd), sig=np.full(len(jd), 0.3))
T = fit.tracklets(); t = time.time()
stB, r, C, J = fit.fit(stA, t0, fit.cat(T, P)); print('time', time.time() - t)
n = len(T['jd']) + len(jd); print('chi2', (r**2).sum(), 'tracklet resid E', np.round(r[:7] * .15, 2), 'N', np.round(r[n:n + 7] * .15, 2)); print('pseudo max resid arcsec', np.abs(np.concatenate([r[7:n], r[n + 7:]]) * .3).max())
print(fit.el_sigma(stB, t0, C)); json.dump(dict(state=list(stB), epoch_jd_tdb=t0, note='orbit B = claimed ZTF orbit (as pseudo-points 2018-2024, 0.3 arcsec) + 7 tracklet observations (0.15 arcsec). Made before any ZTF pixel was opened by the reviewer.'), open('orbitB.json', 'w'))
