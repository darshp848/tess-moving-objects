import json, numpy as np, orb, fit, sys
fit.T1, fit.T2 = 2454700., 2461500.
B = json.load(open('orbitB.json')); st0 = np.array(B['state']); t0 = B['epoch_jd_tdb']
NP = json.load(open('normal_points.json')); T = fit.tracklets(); T['sig'][:] = 0.15
FLOOR = 0.10
Z = dict(jd=np.array([o['jd'] for o in NP]), ra=np.array([o['ra'] for o in NP]), dec=np.array([o['dec'] for o in NP]), site=['I41'] * len(NP), sig=np.array([np.hypot(max(o['sE'], o['sN']), FLOOR) for o in NP]))
def report(name, obs, st_start):
    st, r, C, J = fit.fit(st_start, t0, obs, iters=5); n = len(obs['jd']); chi2 = float((r**2).sum()); dof = 2 * n - 6
    el = fit.el_sigma(st, t0, C); print(f'\n== {name}: {n} points, chi2 {chi2:.1f} for {dof} dof')
    print('   ' + '  '.join(f"{k} {v[0]:.5f}+-{v[1]:.5f}" for k, v in el.items()))
    for i in range(n): print(f"   {obs['site'][i]} {obs['jd'][i]:.3f} E {r[i]*obs['sig'][i]:+.2f} N {r[n+i]*obs['sig'][i]:+.2f} (sigma {obs['sig'][i]:.2f})")
    return st, C, chi2, dof, el
out = {}
stZ, CZ, c2, dof, elZ = report('ZTF normal points only', Z, st0)
# does the ZTF-only orbit predict the tracklets?
r, d, f = fit.model(stZ, t0, T); print('   ZTF-only orbit against the 7 tracklet observations (not in the fit): E', np.round((T['ra'] - r) * np.cos(np.radians(T['dec'])) * 3600, 2), 'N', np.round((T['dec'] - d) * 3600, 2))
# its formal prediction error at the tracklet times
def pred_sigma(st, C, jd, site):
    h = np.array([1e-5] * 3 + [1e-8] * 3); obs = dict(jd=np.atleast_1d(jd), site=[site] * np.size(jd)); r0, d0, _ = fit.model(st, t0, obs); J = np.empty((2 * np.size(jd), 6))
    for k in range(6):
        s2 = st.copy(); s2[k] += h[k]; r1, d1, _ = fit.model(s2, t0, obs); J[:, k] = np.concatenate([(r1 - r0) * np.cos(np.radians(d0)) * 3600, (d1 - d0) * 3600]) / h[k]
    P = J @ C @ J.T; n = np.size(jd); return r0, d0, [P[np.ix_([i, n + i], [i, n + i])] for i in range(n)]
_, _, P = pred_sigma(stZ, CZ, T['jd'][[0, 3]], 'G37'); print('   formal 1-sigma of that prediction (E, N arcsec):', [np.round(np.sqrt(np.diag(p)), 2) for p in P])
out['ztf_only'] = dict(state=list(stZ), chi2=c2, dof=dof, elements=elZ)
stA, CA, c2, dof, elA = report('ALL: ZTF normal points + 7 tracklet observations', fit.cat(T, Z), stZ)
out['all'] = dict(state=list(stA), epoch_jd_tdb=t0, chi2=c2, dof=dof, elements=elA, cov=CA.tolist())
# scaled errors if chi2/dof > 1
s = max(1., np.sqrt(c2 / dof)); out['all']['error_scale'] = s
# predictions: CFHT epochs and now
ep = {'CFHT 2008-10-25': (2454763.76 , '568'), 'CFHT 2009-09-20': (2455094.9126, '568'), 'CFHT 2009-09-21': (2455095.855, '568'), 'now 2026-12-25 08h': (2461399.8333, 'I41'), '2027-01-15 06h': (2461420.75, 'I41')}
out['pred'] = {}
for k, (jd, site) in ep.items():
    try:
        r0, d0, P = pred_sigma(stA, CA, jd, site); w, v = np.linalg.eigh(P[0]); out['pred'][k] = dict(ra=float(r0[0]), dec=float(d0[0]), sig_major=float(np.sqrt(w[1])), sig_minor=float(np.sqrt(w[0])), pa_major_deg=float(np.degrees(np.arctan2(v[0, 1], v[1, 1])) % 180))
        print(k, out['pred'][k])
    except Exception as e: print(k, 'failed', e)
json.dump(out, open('final_orbit.json', 'w'), indent=1)
