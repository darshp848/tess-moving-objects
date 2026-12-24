"""Same sky place on other nights for each p3 night: forced photometry at my measured place in up to NMAX images of other nights (../empty_check.py functions)."""
import sys, json, numpy as np
from datetime import date
import common
from common import fetch, empty_check as ec
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5; res = {}
for t in fetch.IMAGES:
    m = json.load(open(common.OUT + f'meas_{t[0]}_{t[3]}.json'))
    if not m.get('found'): continue
    b = m['ties']['B6']; ra, de = b['ra'], b['dec']; night = m['date_obs'][:10]
    if night in res: continue
    rows = []
    for layer in ('ls-dr11', 'ls-dr10'):
        try: rows += [r + (layer,) for r in ec.listing(ra, de, layer)]
        except Exception as e: print('listing failed', layer, e)
    seen = set(); out = []; d0 = date(*map(int, night.split('-')))
    for r in sorted(rows, key=lambda r: (-(r[2] in 'griz'), -float(r[3]))):
        d6 = r[4][4:10]
        if r[0] in seen or abs((date(2000 + int(d6[:2]), int(d6[2:4]), int(d6[4:6])) - d0).days) <= 1: continue
        seen.add(r[0])
        if sum(1 for o in out if o.get('forced_sn') is not None) >= NMAX: break
        try: o = ec.forced(r[0], r[1], r[5], ra, de)
        except Exception as e: o = dict(expnum=r[0], ccd=r[1], note='failed: %s' % str(e)[:80])
        if o.get('forced_sn') is None: continue          # CCD does not hold the place
        out.append(o)
    res[night] = dict(ra=ra, dec=de, checked=out)
    print(night, [(o['filter'], o['date_obs'][:10], o['exptime'], round(o['forced_sn'], 1), round(o['max_smoothed_sn_within_1p5arcsec'], 1), o['approx_5sigma_limit_mag'] and round(o['approx_5sigma_limit_mag'], 1)) for o in out], flush=True)
    json.dump({'p3_' + k: v for k, v in res.items()}, open(common.OUT + 'empty_check.json', 'w'), indent=1)
