"""More other-night images at two places where the first check (3 images) was thin:
p1 2018-07-13 (worker E reported S/N 3.9 to 4.0 there on other nights) and p2 2024-06-27 (all three first picks were off the CCD edge).
Forced fixed-width Gaussian photometry at my measured place in every listed image of another night (up to NMAX)."""
import sys, os, json, numpy as np
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch, empty_check as ec
NMAX = 20; res = {}
for obj, expnum in (('p2', 1306333), ('p1', 754688)):
    m = json.load(open(ec.OUT + f'meas_{obj}_{expnum}.json')); b = m['ties']['B6']; ra, de = b['ra'], b['dec']; night = m['date_obs'][:10]
    rows = []
    for layer in ('ls-dr11', 'ls-dr10'):
        try: rows += [r + (layer,) for r in ec.listing(ra, de, layer)]
        except Exception as e: print('listing failed', layer, e)
    seen = set(); cand = []
    for r in sorted(rows, key=lambda r: (-(r[2] in 'griz'), -float(r[3]))):
        d6 = r[4][4:10]
        if r[0] in seen: continue
        seen.add(r[0]); dn = date(2000 + int(d6[:2]), int(d6[2:4]), int(d6[4:6])); d0 = date(*map(int, night.split('-')))
        if abs((dn - d0).days) > 1: cand.append(r)
    out = []
    for r in cand[:NMAX]:
        try: o = ec.forced(r[0], r[1], r[5], ra, de)
        except Exception as e: o = dict(expnum=r[0], ccd=r[1], note='failed: %s' % str(e)[:80])
        out.append(o); print(obj, night, o.get('filter'), o.get('date_obs', '')[:10], o.get('exptime'), 'forced S/N %s' % (o.get('forced_sn') and round(o['forced_sn'], 2)), 'max smoothed within 1.5 arcsec %s' % (o.get('max_smoothed_sn_within_1p5arcsec') and round(o['max_smoothed_sn_within_1p5arcsec'], 2)), 'limit', o.get('approx_5sigma_limit_mag') and round(o['approx_5sigma_limit_mag'], 1), o.get('note', ''), flush=True)
    res[f'{obj}_{night}'] = dict(ra=ra, dec=de, n_listed=len(seen), checked=out)
    json.dump(res, open(ec.OUT + 'empty_more.json', 'w'), indent=1)
