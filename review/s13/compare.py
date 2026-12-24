"""Step 4: my positions and orbits against session G's (read only after my_positions.json and my_orbit_*.json were written).
Also evaluates the extra p1 test (2023-06-17 r, rules.txt second addendum). Writes compare.json; compare.md is written by hand from it."""
import sys, os, json, subprocess, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit, fit_orbit
def show(path): return subprocess.run(['git', '-C', HERE, 'show', 'origin/fable-followup-2:' + path], capture_output=True, text=True).stdout
G = {'p2': json.loads(show('results/followup/s0013_1_3_995_1995_obs.json')), 'p1': json.loads(show('results/followup/s0013_1_3_869_1928_obs_G.json'))}
# the two 2018 positions of p1 stand only in G's record table (s0013_1_3_869_1928.md lines 16-17)
G['p1'] += [[58312.16587, 290.010837, -38.829492, None, 'c4d_180713_035806 g'], [58312.17625, 290.010501, -38.829518, None, 'c4d_180713_041303 r']]
M = [r for r in json.load(open(HERE + 'my_positions.json'))['images'] if r.get('found')]
out = dict(positions=[], orbits={})
for obj in ('p1', 'p2'):
    O = json.load(open(HERE + f'my_orbit_{obj}.json')); x = np.array(O['state'])
    for g in G[obj]:
        name = g[4].split()[0]; m = [r for r in M if r['object'] == obj and r['exposure'] == name]
        if not m: out['positions'].append(dict(object=obj, exposure=name, note='not measured by me (not in the viewer); G took it from NSC DR2')); continue
        m = m[0]; c = np.cos(np.radians(m['dec_deg']))
        dra = (m['ra_deg'] - g[1]) * c * 3600; dde = (m['dec_deg'] - g[2]) * 3600; dt = (m['mid_mjd_utc'] - g[0]) * 86400
        # sky motion per second from my orbit, to say what the time difference is worth
        t = Time(m['mid_utc'], scale='utc').jd; p = orbit.predict(np.array([t, t + 600 / 86400]), x0=x, t0=O['epoch_jd_tdb'])
        rate = np.hypot((p[0][1] - p[0][0]) * c * 3600, (p[1][1] - p[1][0]) * 3600) / 600
        out['positions'].append(dict(object=obj, exposure=name, filter=m['filter'], mine_minus_G_ra_arcsec=float(dra), mine_minus_G_dec_arcsec=float(dde), mine_minus_G_time_s=float(dt),
                                     time_difference_worth_arcsec=float(abs(dt) * rate), my_err=[m['err_ra_cosdec_arcsec'], m['err_dec_arcsec']], my_sn=m['sn'], exptime_s=m['exptime_s']))
        print('%s %s %s  dRA %+.3f dDec %+.3f arcsec  dt %+.1f s (worth %.3f arcsec)  my err %.3f %.3f  exptime %.0f' % (obj, name, m['filter'], dra, dde, dt, abs(dt) * rate, m['err_ra_cosdec_arcsec'], m['err_dec_arcsec'], m['exptime_s']))
    out['orbits'][obj] = dict(mine=O['elements_heliocentric_ecliptic'], mine_epoch_jd_tdb=O['epoch_jd_tdb'], mine_chi2=O['chi2'], mine_dof=O['dof'])
# G's states carried to my epoch with my code -> elements in my convention, and sky difference at three dates
GS = {'p2': ([8.857043936, -22.030513372, -19.094317787, 0.00336503916, 0.00071801693, 0.00023479059], 2458668.5),
      'p1': (json.loads(show('results/followup/s0013_1_3_869_1928_fit_G.json'))['state'], 2400000.5 + json.loads(show('results/followup/s0013_1_3_869_1928_fit_G.json'))['epoch_mjd_tdb'])}
for obj, (gs, ge) in GS.items():
    O = json.load(open(HERE + f'my_orbit_{obj}.json')); x = np.array(O['state']); T0 = O['epoch_jd_tdb']; gs = np.array(gs)
    pos = orbit.propagate(gs, ge, np.array([T0 - 1, T0 + 1])); h = 0.05
    gx = np.concatenate([pos(np.array([T0]))[0], (pos(np.array([T0 + h]))[0] - pos(np.array([T0 - h]))[0]) / (2 * h)])
    out['orbits'][obj]['G_at_my_epoch'] = fit_orbit.elements(gx, T0); sky = {}
    for d in ('2019-07-04T00:00:00', '2022-10-09T03:00:00', '2026-12-25T00:00:00'):
        t = np.array([Time(d, scale='utc').jd]); a = orbit.predict(t, x0=x, t0=T0); b = orbit.predict(t, x0=gs, t0=ge)
        sky[d[:10]] = [float((a[0][0] - b[0][0]) * np.cos(np.radians(a[1][0])) * 3600), float((a[1][0] - b[1][0]) * 3600)]
    out['orbits'][obj]['mine_minus_G_sky_arcsec'] = sky
    print(obj, 'mine', {k: round(v, 4) for k, v in O['elements_heliocentric_ecliptic'].items()}); print('    G  ', {k: round(v, 4) for k, v in out['orbits'][obj]['G_at_my_epoch'].items()}); print('    sky mine minus G:', sky)
# extra test p1 2023-06-17
m = [r for r in M if r['object'] == 'p1x'][0]; O = json.load(open(HERE + 'my_orbit_p1.json'))
pr, pd, sa, sd = fit_orbit.predict_cov(np.array(O['state']), np.array(O['cov']), np.array([Time(m['mid_utc'], scale='utc').jd]))
da = (m['ra_deg'] - pr) * np.cos(np.radians(pd)) * 3600; dd = (m['dec_deg'] - pd) * 3600; ta, td = np.hypot(sa, m['err_ra_cosdec_arcsec']), np.hypot(sd, m['err_dec_arcsec'])
out['extra_p1_2023'] = dict(exposure=m['exposure'], mid_utc=m['mid_utc'], measured=[m['ra_deg'], m['dec_deg']], predicted=[pr, pd], pred_err_arcsec=[sa, sd], meas_err_arcsec=[m['err_ra_cosdec_arcsec'], m['err_dec_arcsec']],
                            miss_arcsec=[float(da), float(dd)], sigma=[float(da / ta), float(dd / td)], sn=m['sn'], passes=bool(m['sn'] >= 5 and abs(da / ta) < 3 and abs(dd / td) < 3))
print('extra p1 2023-06-17:', out['extra_p1_2023'])
json.dump(out, open(HERE + 'compare.json', 'w'), indent=1)
