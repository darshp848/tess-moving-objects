"""Writes the table part of SECOND.md from measured.json. Usage: python mkmd.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(HERE + '/measured.json'))
L = ['| image | chip | UTC middle | RA (deg) | Dec (deg) | err RA, Dec (") | S/N | mag (G scale) | width / stars | axis ratio | Gaia N | scatter (") | same place, other night |', '|' + '---|' * 13]
for r in R:
    if 'error' in r: L.append('| %s | error: %s |' % (r['name'], r['error'])); continue
    base = '| %s | %s | %s |' % (r['name'], r['chip'], r['utc_mid'][:21])
    tail = ' %d | %.3f, %.3f |' % (r['gaia_n'], *r['gaia_scatter_arcsec'])
    if not r.get('sources'):
        L.append(base + ' nothing seen | | | max %.1f | limit %.1f | | |' % (r['max_sn_within_4arcsec'], r['limit_3p5_mag']) + tail + ' |'); continue
    for s in r['sources']:
        on = s.get('other_nights')
        if on is None: o = 'not checked'
        elif not on: o = 'no other-night image at hand'
        else:
            hit = [c for c in on if c['max_sn_within_1p2arcsec'] >= 3.5]
            o = ('YES: ' + '; '.join('%s S/N %.1f' % (c['image'].split()[0], c['max_sn_within_1p2arcsec']) for c in hit)) if hit else 'no (%d images, deepest limit %.1f, highest S/N %.1f)' % (len(on), max(c['limit_3p5_mag'] for c in on), max(c['max_sn_within_1p2arcsec'] for c in on))
        p = s.get('panstarrs_stack_within_2arcsec')
        o += '; PS1 stack: ' + (p if isinstance(p, str) else ('none' if not p else 'object r=%.1f' % p[0]['r']))
        L.append(base + ' %.7f | %.7f | %.3f, %.3f | %.1f | %s | %s | %s |' % (s['ra'], s['dec'], *s['err_total_arcsec'], s['sn'], s['mag_gaiaG_scale'], s['width_rel_stars'], s['axis_ratio']) + tail + ' ' + o + (' (joint fit with neighbour)' if s.get('joint_fit_with_neighbour') else '') + ' |')
open(HERE + '/table.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
