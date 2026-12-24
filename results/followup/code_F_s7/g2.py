"""Session F, T8 d (p2): orbit G = TESS track of p2 + DECam nights that passed T8 (no ZTF image in the fit).
Start value of the least squares: worker E's state (only a start; the result does not depend on it). -> W/fit_p2_G.json/.pkl"""
import sys, json, pickle, numpy as np, cloud as c, t8, fit as F, f1, epred
from search import orbit, known
W = t8.W; nm, x, sec = c.PEAKS['p2']; T = t8.Track(sec, c.track(nm, x)[0]); st = json.load(open(W + 'e_p2_ztf.json'))[-1]['fit']
cen = {k: f1.centroid(ccd, ra, de) for k, ccd, ra, de in (('2020-02-03 r', 'decam-929466-N23', 114.40891, 4.91192), ('2020-03-17 r a', 'decam-943708-N24', 113.83995, 5.11231), ('2020-03-17 r b', 'decam-943709-S8', 113.83998, 5.11239), ('2019-12-11 z a', 'decam-916347-N14', 115.40698, 4.87418), ('2019-12-11 z b', 'decam-916348-S19', 115.40693, 4.87419), ('2019-11-13 z', 'decam-907302-N25', 115.73519, 4.99305), ('2020-02-03 g', 'decam-929465-S21', 114.40887, 4.91190), ('2020-01-31 g', 'decam-928195-N23', 114.46525, 4.90131), ('2023-01-28 g', 'decam-1167887-N11', 117.46061, 2.69522))}
for k, v in cen.items(): print(k, 'centroid RA %.6f Dec %.6f mjd mid %.5f' % v)
G = [(57450.11762, 110.057626, 7.908874, 0.25, 'DECam VR 2016-03-03 (NSC, 2 exposures)'), (cen['2020-02-03 r'][2], *cen['2020-02-03 r'][:2], 0.25, 'DECam r 2020-02-03'), (cen['2020-03-17 r a'][2], *cen['2020-03-17 r a'][:2], 0.25, 'DECam r 2020-03-17')]
obs = F.tess_obs(T) + [F.ground_obs(m, a, d, s, t) for (m, a, d, s, t) in G]; f = F.Fit(obs, st['epoch_jd_tdb']); f.solve(np.array(st['barycentric_icrf_state'])); r = f.report(); r['ground'] = [dict(mjd_mid_utc=m, ra=a, dec=d, sig=s, tag=t) for (m, a, d, s, t) in G]
print('G chi2 %.2f dof %d p %.3f; ground chi2 %.2f for %d places' % (r['chi2'], r['dof'], r['p'], r['chi2_ground'], r['n_ground'])); print('  elements', {k_: '%.4f +- %.4f' % tuple(v) for k_, v in r['elements'].items()}); print('  E ZTF  ', {k_: v[0] for k_, v in st['elements'].items()})
for q in r['resid_arcsec']:
    if q['tag'] != 'TESS': print('   resid', q)
print('   TESS resid rms E %.1f N %.1f arcsec' % (np.std([q['dE'] for q in r['resid_arcsec'] if q['tag'] == 'TESS']), np.std([q['dN'] for q in r['resid_arcsec'] if q['tag'] == 'TESS'])))
json.dump(r, open(W + 'fit_p2_G.json', 'w'), indent=1); pickle.dump(f, open(W + 'fit_p2_G.pkl', 'wb'))
# unused places against G
U = [('2015-03-08 VR (NSC, 2 exp)', 57089.12105, 109.033537, 8.632927)] + [(k, v[2], v[0], v[1]) for k, v in cen.items() if k not in ('2020-02-03 r', '2020-03-17 r a')]
D = f.draw(1500); ob = [F.ground_obs(m, 0, 0) for _, m, _, _ in U]; P = f.places(np.r_[f.x[None], D], ob); un = []
for k, (n_, m, a, d) in enumerate(U):
    cd = np.cos(np.radians(d)); X = np.c_[(P[1:, k, 0] - P[0, k, 0]) * cd, P[1:, k, 1] - P[0, k, 1]] * 3600; w = np.sqrt(np.linalg.eigvalsh(np.cov(X.T))); dE, dN = (a - P[0, k, 0]) * cd * 3600, (d - P[0, k, 1]) * 3600; v = np.array([dE, dN]); chi = float(v @ np.linalg.inv(np.cov(X.T) + np.eye(2) * 0.0625) @ v); un.append(dict(what=n_, mjd=m, dE=round(float(dE), 2), dN=round(float(dN), 2), sigma=[round(float(w[1]), 2), round(float(w[0]), 2)], chi2=round(chi, 2))); print('  unused', n_, 'observed minus G: dE %.2f dN %.2f arcsec; G 1-sigma %.2f x %.2f' % (dE, dN, w[1], w[0]))
json.dump(un, open(W + 'p2_unused.json', 'w'))
