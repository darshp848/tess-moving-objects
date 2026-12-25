"""Apply the fixed rules and write measured.json (final) and the table of SECOND.md."""
import os, json, numpy as np
B = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(B + '/' + f))
res, P, Q, C, X = J('measured.json'), J('probes.json'), J('others.json'), J('lscat.json'), J('extra.json')
key = lambda i, s: (i, round(s['ra'], 6), round(s['dec'], 6)); pr = {key(p['id'], p['s']): p['probes'] for p in P}; ps = {key(p['id'], p['s']): p['ps1'] for p in Q}; lc = {key(p['id'], p): p['ls'] for p in C}
for r in res:
    x = X.get(r['id'], {})
    r['highest_true_peak_sn'] = x.get('highest_true_peak_sn')
    if r['kind'] == 'noirlab raw':
        on = r['place_pixel_xy_0based'][0] > 0; r['sources'] = []
        for k in ('star_fwhm_arcsec', 'limit_3p5_mag', 'max_sn_within_10arcsec', 'max_sn_within_1p2arcsec', 'zeropoint_gaiaG', 'star_axis_ratio_median', 'mf_noise_flux'): r.pop(k, None)
        r['not_measurable'] = 'frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid' + ('' if on else '; the region is also off this chip')
        r['accepted'] = False; r['reason'] = r['not_measurable']
    for s in r['sources']:
        if s['sn'] < 5: s.update(accepted=False, reason='S/N below 5'); continue
        k = key(r['id'], s); e = [a for a in x['src'] if abs(a['x'] - s['x']) < .05 and abs(a['y'] - s['y']) < .05][0]; why = []
        s.update(checks={a: v for a, v in e.items() if a not in ('x', 'y', 'sn')}, other_nights=[p for p in pr[k] if 'error' not in p], panstarrs_dr2_2arcsec=ps[k], legacy_dr10_3arcsec=lc[k])
        w, q = s['width_rel_stars'], s['axis_ratio']; okshape = .7 <= w <= 1.4 and q < 1.6
        if not okshape and s['sn'] < 8:
            okshape = e['width_95'][0] <= w <= e['width_95'][1] and e['ratio_95'][0] <= q <= e['ratio_95'][1]; s['shape_rule'] = 'planted copies'
        if not okshape: why.append('shape: width %.2f, ratio %.2f' % (w, q))
        det = [p for p in s['other_nights'] if p['sn_1p0'] >= 3.5]; cl = {p['utc_mid'][:10] for p in s['other_nights'] if p['deep_enough'] and p['sn_1p0'] < 3.5}
        if det: why.append('S/N 3.5 or more at the place on %d other night(s), highest %.1f' % (len(det), max(p['sn_1p0'] for p in det)))
        if len(cl) < 2: why.append('fewer than two deep enough empty nights')
        fx = [c for c in lc[k] if c['sep'] <= 2 and min(v for v in (c['g'], c['r'], c['z']) if v) < s['mag_gaiaG_scale'] + 2.5]
        if fx: why.append('fixed catalogue source %.2f arcsec away (Legacy DR10, r %s)' % (fx[0]['sep'], fx[0]['r']))
        if e['flagged_within_4px']: why.append('%d flagged pixels within 4 px' % e['flagged_within_4px'])
        if e['edge_px'] < 8: why.append('fit box off the chip')
        if r['gaia_n'] < 15: why.append('fewer than 15 Gaia stars')
        s['accepted'] = not why; s['reason'] = '; '.join(why) if why else 'all rules hold'
json.dump(res, open(B + '/../measured2.json', 'w'), indent=1)
def nights(s): return ', '.join('%s %s %.1f%s' % (p['utc_mid'][:10], p['band'], p['sn_1p0'], '' if p['deep_enough'] else ' (too shallow)') for p in s['other_nights'])
T = ['| id | image | UTC middle | result | RA | Dec | error RA, Dec (arcsec) | S/N | mag | width | ratio | other nights: S/N within 1 arcsec |', '|' + '---|' * 12]
for r in res:
    h = '| %s | %s (%s) | %s | ' % (r['id'], r['name'], r['band'], r['utc_mid']); a = [s for s in r['sources'] if s['accepted']]
    for s in a: T.append(h + 'accepted | %.7f | %.7f | %.3f, %.3f | %.2f | %.2f | %.2f | %.2f | %s |' % (s['ra'], s['dec'], *s['err_total_arcsec'], s['sn'], s['mag_gaiaG_scale'], s['width_rel_stars'], s['axis_ratio'], nights(s)))
    if not a:
        n = 'nothing accepted; '
        if r['kind'] == 'noirlab raw': n += r['not_measurable']
        elif r.get('max_sn_within_10arcsec') is None: n += 'region is off this chip (centre at pixel x %.0f, y %.0f)' % tuple(r['place_pixel_xy_0based'])
        elif r['sources']: n += 'highest S/N %.2f, rejected' % r['sources'][0]['sn']
        else: n += 'highest peak S/N %.2f (3.5 limit mag %.2f)' % (r['highest_true_peak_sn'], r['limit_3p5_mag'])
        T.append(h + n + ' | | | | | | | | |')
R = ['| id | RA | Dec | S/N | mag | width | ratio | reason |', '|' + '---|' * 8]
for r in res:
    for s in r['sources']:
        if s['sn'] >= 5 and not s['accepted']: R.append('| %s | %.6f | %.6f | %.1f | %.2f | %.2f | %.2f | %s |' % (r['id'], s['ra'], s['dec'], s['sn'], s['mag_gaiaG_scale'], s['width_rel_stars'], s['axis_ratio'], s['reason']))
I = ['| image | UTC middle | Gaia stars | scatter RA, Dec (arcsec) | star FWHM (arcsec) | 3.5 limit mag |', '|' + '---|' * 6]; seen = set()
for r in res: I.append('| %s %s | %s | %s | %s | %s | %s |' % (r['id'], r['name'], r['utc_mid'], r['gaia_n'], ', '.join(map(str, r['gaia_scatter_arcsec'])), r.get('star_fwhm_arcsec'), r.get('limit_3p5_mag')))
open(B + '/tables.txt', 'w').write('\n'.join(T) + '\n@@\n' + '\n'.join(R) + '\n@@\n' + '\n'.join(I))
