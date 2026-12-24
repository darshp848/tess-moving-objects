"""Compare my blind S17 positions and orbit with session A's (origin/archive-hunt, commit 817f59b). Run after my file was frozen."""
import sys, os, json, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit, fit_orbit
A = '/home/user/work-r/s17/A/'
M = json.load(open(HERE + 'my_positions.json'))['images']; my = json.load(open(HERE + 'my_orbit.json')); x = np.array(my['state']); orbit.T0 = my['epoch_jd_tdb']
P = {p['image']: p for p in json.load(open(A + 's17_positions.json')) if p.get('site') == 'W84'}
print('| image | filter | dRA*cosDec (arcsec) | dDec (arcsec) | combined 1-sigma | dRA (sigma) | dDec (sigma) | dt mine-A (s) | motion in dt (arcsec) | my S/N / A | my mag / A | my sigma RA, Dec / A |'); print('|---|---|---|---|---|---|---|---|---|---|---|---|')
rows = []
for m in M:
    a = P[m['exposure']]; c = np.cos(np.radians(m['dec_deg'])); tj = Time(m['mid_utc'], scale='utc').jd
    dra = (m['ra_deg'] - a['ra']) * c * 3600; dde = (m['dec_deg'] - a['dec']) * 3600; dt = (tj - a['jd_mid']) * 86400
    ca, cd = np.hypot(m['err_ra_cosdec_arcsec'], a['sig'][0]), np.hypot(m['err_dec_arcsec'], a['sig'][1])
    a1, d1, _ = orbit.predict(np.array([tj - 0.02, tj + 0.02]), x0=x, t0=orbit.T0); rate = np.array([(a1[1] - a1[0]) * c * 3600, (d1[1] - d1[0]) * 3600]) / (0.04 * 86400)
    rows.append(dict(image=m['exposure'], dra=dra, ddec=dde, comb=[ca, cd], nsig=[dra / ca, dde / cd], dt_s=dt, motion=(rate * dt).tolist(), rate_arcsec_per_hour=(rate * 3600).tolist(), dmag=m['mag'] - a['mag']))
    print('| %s | %s | %+.3f | %+.3f | %.3f, %.3f | %+.2f | %+.2f | %+.2f | %+.4f, %+.4f | %.1f / %.1f | %.2f / %.2f | %.3f, %.3f / %.3f, %.3f |' % (m['exposure'], m['filter'], dra, dde, ca, cd, dra / ca, dde / cd, dt, *(rate * dt), m['sn'], a['snr'], m['mag'], a['mag'],
          m['err_ra_cosdec_arcsec'], m['err_dec_arcsec'], a['sig'][0], a['sig'][1]))
D = np.array([[r['dra'], r['ddec']] for r in rows]); print('\nrms difference: RA %.3f, Dec %.3f arcsec; largest %.3f arcsec; largest in sigma %.2f' % (np.sqrt((D[:, 0] ** 2).mean()), np.sqrt((D[:, 1] ** 2).mean()), abs(D).max(), max(abs(np.array([r['nsig'] for r in rows]).ravel()))))
# orbits side by side: A's states (assumed barycentric ICRF, epoch JD TDB) moved to my epoch with my code
t = np.array([Time(m['mid_utc'], scale='utc').jd for m in M]); ra = np.array([m['ra_deg'] for m in M]); de = np.array([m['dec_deg'] for m in M]); ea = np.array([m['err_ra_cosdec_arcsec'] for m in M]); ed = np.array([m['err_dec_arcsec'] for m in M])
print('\nmy orbit (5 DECam positions): state at JD %.2f TDB' % orbit.T0, np.array2string(x, precision=8)); print('   1-sigma', np.array2string(np.sqrt(np.diag(np.array(my['cov']))), precision=8)); print('   elements', {k: round(v, 4) for k, v in my['elements_barycentric_ecliptic'].items()})
out = dict(positions=rows, orbits={})
for name in ('s17_orbit8.json', 's17_orbit_nights_only.json'):
    o = json.load(open(A + name)); s = np.array(o['state']); ep = o['epoch']
    f = orbit.propagate(s, ep, np.array([orbit.T0])); h = 1e-3; p0 = f(np.array([orbit.T0]))[0]; v0 = (f(np.array([orbit.T0 + h]))[0] - f(np.array([orbit.T0 - h]))[0]) / (2 * h); sA = np.concatenate([p0, v0])
    T0 = orbit.T0; pr, pd, _ = orbit.predict(t, x0=s, t0=ep)
    dra = (ra - pr) * np.cos(np.radians(de)) * 3600; dde = (de - pd) * 3600; chi = float(((dra / ea) ** 2 + (dde / ed) ** 2).sum())
    d = x - sA; C = np.array(my['cov']); c2 = float(d @ np.linalg.solve(C, d))
    print('\nA %s (epoch %.4f, chi2 %.1f for n=%s; %s)' % (name, ep, o['chi2'], o.get('n'), o.get('source', '')[:60]))
    print('   moved to my epoch with my code:', np.array2string(sA, precision=8)); print('   mine minus A:', np.array2string(d, precision=8), ' chi2 against my covariance alone: %.1f for 6' % c2)
    print('   my positions minus A orbit (arcsec):', ' '.join('%+.3f,%+.3f' % (a_, b_) for a_, b_ in zip(dra, dde)), ' chi2 %.1f for 10 numbers (no fit)' % chi)
    out['orbits'][name] = dict(state_at_my_epoch=sA.tolist(), mine_minus_A=d.tolist(), chi2_state_vs_my_cov=c2, my_positions_minus_A_orbit=[dra.tolist(), dde.tolist()], chi2_my_positions=chi)
    for iso in ('2018-09-02T06:00:57.431', '2026-12-24T12:00:00', '2027-10-15T04:00:00'):
        tj = Time(iso, scale='utc').jd; a1, d1, _ = orbit.predict(tj, x0=x, t0=T0); a2, d2, _ = orbit.predict(tj, x0=s, t0=ep)
        print('   %s: mine %.5f %+.5f, A %.5f %+.5f, mine minus A %+.2f %+.2f arcsec' % (iso, a1[0], d1[0], a2[0], d2[0], (a1[0] - a2[0]) * np.cos(np.radians(d1[0])) * 3600, (d1[0] - d2[0]) * 3600))
json.dump(out, open(HERE + 'compare.json', 'w'), indent=1)
