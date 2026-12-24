"""Compare my blind positions with the lead's v2 and final files. Run only after my_positions.json was frozen."""
import sys, os, json, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit, fit_orbit
O = '/home/user/work-r/peak3/out/'
mine = json.load(open(HERE + 'my_positions.json'))['images']
fin = json.load(open(O + 'lead_final.json')); v2 = json.load(open(O + 'lead_v2.json'))
myorb = json.load(open(HERE + 'my_orbit.json')); x = np.array(myorb['state'])
def key(s): return s[:10] if s.startswith('c4d_') else 'c4d_240401'
F = {key(o['image']): o for o in fin['observations']}; V = {key(o['image']): o for o in v2['observations'] if o['image'].startswith('c4d')}
out = []; lines = []
for m in mine:
    k = key(m['exposure']) if m['exposure'].startswith('c4d') else 'c4d_240401'
    # two same-night images share the date: match on filter too
    cf = [o for o in fin['observations'] if o['expnum'] == m['expnum']][0]
    cv = [o for o in v2['observations'] if o['image'].startswith('c4d') and abs(o['mjd_mid_utc'] - m['mid_mjd_utc']) < 2e-4][0]
    c = np.cos(np.radians(m['dec_deg'])); tj = Time(m['mid_utc'], scale='utc').jd
    # sky motion per second from my orbit
    a1, d1, _ = orbit.predict(np.array([tj - 0.02, tj + 0.02]), x0=x)
    rate = np.array([(a1[1] - a1[0]) * c * 3600, (d1[1] - d1[0]) * 3600]) / (0.04 * 86400)   # arcsec per s
    r = dict(exposure=m['exposure'], expnum=m['expnum'], filter=m['filter'], rate_arcsec_per_hour=(rate * 3600).tolist())
    for tag, o in (('final', cf), ('v2', cv)):
        dra = (m['ra_deg'] - o['ra_deg']) * c * 3600; dde = (m['dec_deg'] - o['dec_deg']) * 3600; dt = (m['mid_mjd_utc'] - o['mjd_mid_utc']) * 86400
        if tag == 'final': sa, sd = o['sigma_ra_cosdec_arcsec'], o['sigma_dec_arcsec']
        else: sa = sd = o['sigma_arcsec']
        ca, cd = np.hypot(sa, m['err_ra_cosdec_arcsec']), np.hypot(sd, m['err_dec_arcsec'])
        mv = rate * dt   # how far the object moves in the time difference
        r[tag] = dict(dra=dra, ddec=dde, dt_s=dt, lead_sig=[sa, sd], comb_sig=[ca, cd], nsig=[dra / ca, dde / cd], motion_in_dt_arcsec=mv.tolist(),
                      dra_same_time=dra - mv[0], ddec_same_time=dde - mv[1], dmag=(m['mag'] - o['mag']) if o.get('mag') else None, lead_mag=o.get('mag'), lead_sn=o.get('snr'))
    out.append(r)
json.dump(out, open(HERE + 'compare.json', 'w'), indent=1)
for tag in ('final', 'v2'):
    print('\n### mine minus lead (%s)\n' % tag)
    print('| image | filter | dRA*cosDec (arcsec) | dDec (arcsec) | combined 1-sigma RA, Dec | dRA (sigma) | dDec (sigma) | dt mine-lead (s) | motion in dt (arcsec) | my mag | lead mag | my S/N | lead S/N |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for m, r in zip(mine, out):
        q = r[tag]
        print('| %s | %s | %+.3f | %+.3f | %.3f, %.3f | %+.2f | %+.2f | %+.2f | %+.4f, %+.4f | %.2f | %s | %.1f | %s |' % (m['exposure'][:17] if m['exposure'].startswith('c4d') else '2024-04-01 (1285454)', m['filter'], q['dra'], q['ddec'], q['comb_sig'][0], q['comb_sig'][1],
              q['nsig'][0], q['nsig'][1], q['dt_s'], q['motion_in_dt_arcsec'][0], q['motion_in_dt_arcsec'][1], m['mag'], q['lead_mag'], m['sn'], q['lead_sn']))
    A = np.array([[r[tag]['dra'], r[tag]['ddec']] for r in out]); N = np.array([r[tag]['nsig'] for r in out])
    print('\nmean difference: RA %+.3f, Dec %+.3f arcsec; rms: RA %.3f, Dec %.3f; sum of squared sigma units: %.1f for %d numbers; largest |sigma| %.2f' % (A[:, 0].mean(), A[:, 1].mean(),
          np.sqrt((A[:, 0] ** 2).mean()), np.sqrt((A[:, 1] ** 2).mean()), (N ** 2).sum(), N.size, abs(N).max()))
# orbit fits with my code: lead final positions, their times and errors
t = np.array([Time(o['mjd_mid_utc'], format='mjd', scale='utc').jd for o in fin['observations']]); ra = np.array([o['ra_deg'] for o in fin['observations']]); de = np.array([o['dec_deg'] for o in fin['observations']])
ea = np.array([o['sigma_ra_cosdec_arcsec'] for o in fin['observations']]); ed = np.array([o['sigma_dec_arcsec'] for o in fin['observations']])
xl, covl, chil = fit_orbit.fit(t, ra, de, ea, ed)
print('\nmy code fitted to the LEAD final positions (their times, their errors): chi2 %.2f for 22 numbers, 16 dof' % chil)
ls = np.array(fin['orbit']['barycentric_icrf_state_au_auday'])
print('my fit of lead positions minus lead final state:', np.array2string(xl - ls, precision=9))
print('my orbit (my positions) minus lead final state :', np.array2string(x - ls, precision=9))
print('my 1-sigma                                    :', np.array2string(np.sqrt(np.diag(np.array(myorb['cov']))), precision=9))
d = x - ls; C = np.array(myorb['cov']) + np.array(fin['orbit']['covariance'])
print('state difference in sigma units (my cov + lead cov, treated as independent, which they are not: same pixels): chi2 %.2f for 6' % (d @ np.linalg.solve(C, d)))
print('lead orbit chi2 as stated in their file:', {k: v for k, v in fin['orbit'].items() if 'chi' in k.lower() or k in ('numbers', 'dof', 'parameters')})
# predictions from both orbits at a few dates
for lab, iso in (('2025-06-01T03:22:38', '2025-06-01T03:22:38'), ('2026-12-24T12:00', '2026-12-24T12:00:00'), ('2027-04-10T04:00', '2027-04-10T04:00:00')):
    tj = Time(iso, scale='utc').jd; a, b, _ = orbit.predict(tj, x0=x); a2, b2, _ = orbit.predict(tj, x0=ls)
    print('prediction %s: mine %.5f %+.5f ; lead final state through my code %.5f %+.5f ; diff %+.3f %+.3f arcsec' % (lab, a[0], b[0], a2[0], b2[0], (a[0] - a2[0]) * np.cos(np.radians(b[0])) * 3600, (b[0] - b2[0]) * 3600))
for p in fin['predictions_W84']: print('lead prediction listed:', p)
