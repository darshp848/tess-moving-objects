import json, numpy as np, orb, fit
fit.T1, fit.T2 = 2454700., 2461500.
F = json.load(open('final_orbit.json'))['all']; st0 = np.array(F['state']); t0 = F['epoch_jd_tdb']
NP = json.load(open('normal_points.json')); T = fit.tracklets(); CF = json.load(open('cfht_astrometry.json'))
Z = dict(jd=np.array([o['jd'] for o in NP]), ra=np.array([o['ra'] for o in NP]), dec=np.array([o['dec'] for o in NP]), site=['I41'] * len(NP), sig=np.array([np.hypot(max(o['sE'], o['sN']), 0.10) for o in NP]))
C = dict(jd=np.array([o['jd'] for o in CF]), ra=np.array([o['ra'] for o in CF]), dec=np.array([o['dec'] for o in CF]), site=['568'] * len(CF), sig=np.array([0.15 if o['differenced'] else 0.10 for o in CF]))
obs = fit.cat(fit.cat(C, T), Z); st, r, Cv, J = fit.fit(st0, t0, obs, iters=5); n = len(obs['jd']); chi2 = float((r**2).sum()); dof = 2 * n - 6
el = fit.el_sigma(st, t0, Cv); print(f'ALL + CFHT: {n} points, chi2 {chi2:.1f} for {dof} dof'); print('   ' + '  '.join(f"{k} {v[0]:.5f}+-{v[1]:.5f}" for k, v in el.items()))
for i in range(n): print(f"   {obs['site'][i]} {obs['jd'][i]:.3f} E {r[i]*obs['sig'][i]:+.2f} N {r[n+i]*obs['sig'][i]:+.2f} (sigma {obs['sig'][i]:.2f})")
print('chi2 by group: CFHT', float((np.concatenate([r[:7], r[n:n+7]])**2).sum()), 'tracklets', float((np.concatenate([r[7:14], r[n+7:n+14]])**2).sum()), 'ZTF', float((np.concatenate([r[14:n], r[n+14:]])**2).sum()))
out = dict(state=list(st), epoch_jd_tdb=t0, frame='barycentric ICRF, au and au/day', chi2=chi2, dof=dof, elements_heliocentric_ecliptic_J2000=el, cov=Cv.tolist(), n_obs=dict(cfht=7, tracklets=7, ztf_normal_points=len(NP)))
def pred(jd, site):
    h = np.array([1e-5] * 3 + [1e-8] * 3); o = dict(jd=np.atleast_1d(jd), site=[site]); r0, d0, _ = fit.model(st, t0, o); Jm = np.empty((2, 6))
    for k in range(6):
        s2 = st.copy(); s2[k] += h[k]; r1, d1, _ = fit.model(s2, t0, o); Jm[:, k] = [(r1[0] - r0[0]) * np.cos(np.radians(d0[0])) * 3600 / h[k], (d1[0] - d0[0]) * 3600 / h[k]]
    P = Jm @ Cv @ Jm.T; w, v = np.linalg.eigh(P); return dict(ra=float(r0[0]), dec=float(d0[0]), sig_major=float(np.sqrt(w[1])), sig_minor=float(np.sqrt(w[0])), pa_major_deg=float(np.degrees(np.arctan2(v[0, 1], v[1, 1])) % 180))
out['pred'] = {k: pred(jd, s) for k, (jd, s) in {'CFHT 2008-10-25.26 (1038243 mid)': (2454763.7621, '568'), 'CFHT 2008-10-27.28 (1038341 mid)': (2454765.7806, '568'), '2026-12-25 08:00 UTC I41': (2461399.8333, 'I41'), '2027-01-15 06:00 UTC I41': (2461420.75, 'I41'), '2027-12-15 08:00 UTC I41': (2461754.8333, 'I41')}.items()}
for k, v in out['pred'].items(): print(k, v)
json.dump(out, open('final_orbit2.json', 'w'), indent=1)
