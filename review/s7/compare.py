"""Compare my blind S7 1-4 positions and ground-only orbit with session F's record. Run after my file was frozen."""
import sys, os, json, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit, s7_orbit as so
F = json.load(open('/home/user/work-r/s7/F/F.json')); M = json.load(open(HERE + 'my_positions.json'))['images']; my = json.load(open(HERE + 'my_orbit.json'))
x = np.array(my['state']); C = np.array(my['cov']); orbit.T0 = my['epoch_jd_tdb']
print('| image | filter | dRA*cosDec | dDec | my 1-sigma | dt (s) | my S/N / F | F status |'); print('|---|---|---|---|---|---|---|---|')
rows = []
for m in M:
    k = m['exposure'][:17]; f = F['T8_pixels'].get(k, {}); ins = f.get('inside') or f.get('candidates') or []
    if not ins: print('| %s | %s | - | - | - | - | %.1f / - | %s |' % (k, m['filter'], m['sn'], f.get('status'))); continue
    c = np.cos(np.radians(m['dec_deg'])); best = min(ins, key=lambda q: abs(q['ra'] - m['ra_deg']) * c + abs(q['dec'] - m['dec_deg']))
    dra = (m['ra_deg'] - best['ra']) * c * 3600; dde = (m['dec_deg'] - best['dec']) * 3600; dt = (m['mid_mjd_utc'] - f.get('mjd', np.nan)) * 86400
    rows.append(dict(image=k, dra=dra, ddec=dde, dt=dt, sn=[m['sn'], best['sn']]))
    print('| %s | %s | %+.3f | %+.3f | %.3f, %.3f | %+.2f | %.1f / %.1f | %s, counts %s |' % (k, m['filter'], dra, dde, m['err_ra_cosdec_arcsec'], m['err_dec_arcsec'], dt, m['sn'], best['sn'], f.get('status'), f.get('counts')))
D = np.array([[r['dra'], r['ddec']] for r in rows]); print('\nrms difference RA %.3f Dec %.3f arcsec, largest %.3f, mean %+.3f %+.3f' % (np.sqrt((D[:, 0] ** 2).mean()), np.sqrt((D[:, 1] ** 2).mean()), abs(D).max(), D[:, 0].mean(), D[:, 1].mean()))
# F's three ground points against my ground-only orbit
print('\nF ground points used in orbit G, against my ground-only orbit:')
out = dict(positions=rows, F_ground_vs_my_orbit=[])
G = F['orbit_G']['ground'] + [dict(mjd_mid_utc=57089.12105, ra=F['T8_nsc_nights']['2015-03-08']['ra'], dec=F['T8_nsc_nights']['2015-03-08']['dec'], sig=0.25, tag='DECam VR 2015-03-08 (NSC), not used by F')]
for g in G:
    pa, pd, P = so.sky_cov(x, C, g['mjd_mid_utc'] + 2400000.5); c = np.cos(np.radians(pd)); d = np.array([(g['ra'] - pa) * c * 3600, (g['dec'] - pd) * 3600])
    Cc = P + np.eye(2) * 0.1 ** 2; c2 = float(d @ np.linalg.solve(Cc, d))
    print('  %-40s F minus my orbit %+.2f %+.2f arcsec; my prediction 1-sigma %.2f %.2f; chi2 %.2f for 2 (0.1 arcsec added for the F point)' % (g['tag'], d[0], d[1], *np.sqrt(np.diag(P)), c2))
    out['F_ground_vs_my_orbit'].append(dict(tag=g['tag'], d=d.tolist(), pred_sigma=np.sqrt(np.diag(P)).tolist(), chi2=c2))
# my fit with the NSC 2016 point added (catalogue position, 0.15 arcsec assumed)
R, t, ra, de, era, ede = so.R, so.t, so.ra, so.de, so.era, so.ede
g = F['orbit_G']['ground'][0]
so.t = np.append(t, g['mjd_mid_utc'] + 2400000.5); so.ra = np.append(ra, g['ra']); so.de = np.append(de, g['dec']); so.era = np.append(era, 0.15); so.ede = np.append(ede, 0.15)
x2, C2, chi2 = so.fit(np.arange(len(so.t)), x)
el2 = so.elements(x2); print('\nmy 10 positions + the NSC 2016-03-03 catalogue place (0.15 arcsec): chi2 %.2f for %d dof; elements' % (chi2, 2 * len(so.t) - 6), {k: round(v, 4) for k, v in el2.items()})
# orbits side by side at F's epoch
fs = np.array(F['orbit_G']['barycentric_icrf_state']); fe = F['orbit_G']['epoch_jd_tdb']
def at(xx, tt):
    f = orbit.propagate(xx, orbit.T0, np.array([tt])); h = 1e-3; p0 = f(np.array([tt]))[0]; v0 = (f(np.array([tt + h]))[0] - f(np.array([tt - h]))[0]) / (2 * h); return np.concatenate([p0, v0])
m1 = at(x, fe); m2 = at(x2, fe)
print('\nstate at F epoch JD %.4f TDB' % fe); print('  F orbit G (TESS + 3 ground):', np.array2string(fs, precision=7)); print('  mine, ground only (10 pos):', np.array2string(m1, precision=7)); print('  mine minus F:', np.array2string(m1 - fs, precision=7)); print('  mine + NSC 2016 minus F:', np.array2string(m2 - fs, precision=7))
print('elements  F G:', {k: (round(v[0], 4), round(v[1], 4)) for k, v in F['orbit_G']['elements'].items()}); print('elements mine:', {k: round(v, 4) for k, v in my['elements_barycentric_ecliptic'].items()}, '(barycentric; F may be heliocentric)')
out.update(my_plus_nsc2016=dict(chi2=chi2, dof=2 * len(so.t) - 6, elements=el2, state=x2.tolist()), state_at_F_epoch=dict(F=fs.tolist(), mine=m1.tolist(), mine_plus_nsc=m2.tolist()))
json.dump(out, open(HERE + 'compare.json', 'w'), indent=1)
