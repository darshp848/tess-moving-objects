"""Tables for results/followup/<object>_single_nights.md, made from the result files. python report.py s17|p4  -> prints markdown"""
import sys, json, numpy as np, places
from astropy.time import Time; from astropy.coordinates import SkyCoord; import astropy.units as u
nm = sys.argv[1]; R0 = '../../results/archive/'; P = json.load(open(R0 + nm + '_positions.json')); o = json.load(open(R0 + dict(s17='s17_orbit8.json', p4='peak4_orbit3.json')[nm])); G = {str(r['night']): r for r in json.load(open(R0 + nm + '_ps1_nights.json'))}; res = o['residuals']; O = []
print('| Night | Middle of the exposures (UTC) | Images | Station | RA (deg) | Dec (deg) | Error (") | S/N | Magnitude | Minus orbit E, N (") |\n|---|---|---|---|---|---|---|---|---|---|')
for p in P:
    if not p.get('use', True): continue
    k = p['image']; t = Time(p['jd_mid'], format='jd').iso; cam = 'SDSS run %s camcol %s field %s' % (p['run'], p['camcol'], p['field']) if 'sdss' in k else 'DECam ' + k + ' ' + p['filt'] if k.startswith('c4d') else ('Pan-STARRS ' if 'ps1' in k else 'ZTF ') + '+'.join(k.split('-')[-1]) + ', %d images' % len(p['images'])
    m = ', '.join(f'{f} {v[0]:.2f} ± {v[1]:.2f}' for f, v in p['mags'].items()) if 'mags' in p else ('mixed filters' if k.endswith('-gr') and 'ps1' in k else 'not measured' if 'ztf' in k else f"{p['filt']} {p['mag']:.2f} ± {p['mag_err']:.2f}")
    r = res.get(k, [np.nan] * 2); print(f"| {t[:10]} | {t[11:21]} | {cam} | {p['site']} | {p['ra']:.6f} | {p['dec']:+.6f} | {p['sig'][0]:.2f}, {p['sig'][1]:.2f} | {p['snr']:.1f} | {m} | {r[0]:+.2f}, {r[1]:+.2f} |")
print('\n### Image names\n')
for p in P:
    if not p.get('use', True): continue
    if p.get('images'): print('- %s: %s' % (Time(p['jd_mid'], format='jd').iso[:10], ', '.join(x.replace('rings.v3.skycell.', '') for x in p['images'])))
    elif p['key'].startswith('decam'): print('- %s: %s (Legacy Surveys chip %s)' % (Time(p['jd_mid'], format='jd').iso[:10], p['image'], p['key']))
    elif p['key'].startswith('c4d'): print('- %s: %s' % (Time(p['jd_mid'], format='jd').iso[:10], p['key']))
    else: print('- %s: %s, objID %s' % (Time(p['jd_mid'], format='jd').iso[:10], p['key'], p.get('objID')))
print('\n### Pan-STARRS nights that do not pass\n\n| Night | Images used | Expected S/N | Found | Remark |\n|---|---|---|---|---|'); ok = {p['image'].split('-')[2] for p in P if p['image'].startswith('ps1') and p.get('use', True)}
for n, r in sorted(G.items()):
    if n in ok: continue
    d = Time(float(n) + 2400000.5, format='jd').iso[:10]
    if 'sn' in r: print(f"| {r['utc_mid'][:10]} {r['filt']} | {r['n_used']} | {r['expected']:.1f} | {r['sn']:.1f} | {'width %.2f, fails' % r['width_ratio'] if r['sn'] >= 5 and abs(r['width_ratio'] - 1) >= .3 else ''} |")
    elif r.get('expected'): print(f"| {r['utc_mid'][:10]} {r['filt']} | {r['n_used']} | {r['expected']:.1f} | no peak | |")
    else: print(f'| {d} | 0 | | | no usable pixel at the place |')
Z = json.load(open(R0 + nm + '_ztf_nights.json')); s = [r for r in Z if 'sn' in r]; print('\nZTF nights stacked: %d, with the place on good pixels: %d, S/N 5 or more: %d. S/N of the others: %.1f to %.1f.' % (len(Z), len(s), sum(r['sn'] >= 5 for r in s), min(r['sn'] for r in s), max(r['sn'] for r in s if r['sn'] < 5)))
