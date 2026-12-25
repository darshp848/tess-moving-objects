"""Tables for RESULT.md from the json files (markdown to stdout)."""
import json; P = json.load(open('second/positions.json')); RES = {}
for ob in ('A11', 'A14'):
    o = json.load(open(f'second/orbit_{ob}.json')); R = {r['image']: r for r in o['residuals']}; L = {a['night']: a for a in o['nights_left_out']}
    print(f'\n### {ob}: positions\n| Date, station | Image | Label | S/N | RA, Dec (deg) | Error E, N | From the prediction E, N | Residual in sigma E, N |\n|---|---|---|---|---|---|---|---|')
    for p in P['positions']:
        if p['object'] == ob: print('| %s %s | %s | %s | %.1f | %.6f %+.6f | %.3f %.3f | %+.2f %+.2f | %+.1f %+.1f |' % (p['utc_mid'][:10], p['stn'], p['image'].replace('rings.v3.skycell.', '').replace('_sciimg.fits', '')[:32], p['label'], p['sn'], p['ra_deg'], p['dec_deg'], p['rms_ra'], p['rms_dec'], *p['measured_minus_predicted'], *R[p['image']]['sigma']))
    print(f'\n### {ob}: every night left out\n| Night | Kind | Miss E, N (arcsec) | Error of the prediction | Chance |\n|---|---|---|---|---|')
    for a in o['nights_left_out']: print('| %s | %s | %+.3f %+.3f | %.3f %.3f | %.4f |' % (a['night'], ', '.join(a['kinds']), *a['miss'], *a['prediction_error'], a['chance']))
