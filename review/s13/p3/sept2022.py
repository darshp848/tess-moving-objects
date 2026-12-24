"""A check of G's "mild tension": the 2022-09-10 z images (not in G's five nights). My six-position orbit predicts the place;
forced fixed-width Gaussian photometry there (../empty_check.py forced()), and the same on the two October images at my measured
places, so that the fluxes are on one scale (header MAGZERO). No source is searched for; this is a forced measurement.
Also any other viewer exposure within 2 days of the given dates. Usage: sept2022.py"""
import sys, os, json, numpy as np
from astropy.time import Time
import common
from common import fetch, empty_check as ec
import orbit, fit_orbit as fo
HERE = common.HERE
O = json.load(open(HERE + 'my_orbit_p3.json')); x = np.array(O['state']); cov = np.array(O['cov']); out = []
def name_jd(n):
    d, t = n.split('_')[1:3]; return Time(f'20{d[:2]}-{d[2:4]}-{d[4:6]}T{t[:2]}:{t[2:4]}:{t[4:6]}', scale='utc').jd + 45 / 86400
for day in ('2022-09-10T04:30:00',):
    t = np.array([Time(day, scale='utc').jd]); ra, de, sa, sd = fo.predict_cov(x, cov, t)
    rows = []
    for layer in ('ls-dr11', 'ls-dr10'): rows += [r + (layer,) for r in ec.listing(ra, de, layer)]
    for r in sorted(set(rows)):
        if not r[4].startswith('c4d_2209'): continue
        tt = np.array([name_jd(r[4])]); ra, de, sa, sd = fo.predict_cov(x, cov, tt)
        o = ec.forced(r[0], r[1], r[5], ra, de); o.update(name=r[4], pred=[ra, de], pred_err=[sa, sd]); out.append(o)
        print(r[4], r[2], 'pred %.6f %.6f +- %.2f %.2f' % (ra, de, sa, sd), {k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items() if k in ('forced_sn', 'max_smoothed_sn_within_1p5arcsec', 'approx_5sigma_limit_mag', 'fwhm_arcsec', 'edge_px', 'note', 'exptime')}, flush=True)
for t in fetch.IMAGES[4:]:
    m = json.load(open(common.OUT + f'meas_p3_{t[3]}.json')); b = m['ties']['B6']
    f = fetch.ccd_file(t[3], t[4], t[5]); o = ec.forced(t[3], t[4], t[5], b['ra'], b['dec']); o.update(name=t[1]); out.append(o)
    print(t[1], 'at my measured place', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items() if k in ('forced_sn', 'approx_5sigma_limit_mag', 'fwhm_arcsec')}, flush=True)
for o in out:
    if o.get('forced_sn') and o.get('approx_5sigma_limit_mag'): o['implied_mag_header_zp'] = float(o['approx_5sigma_limit_mag'] - 2.5 * np.log10(max(o['forced_sn'], 0.01) / 5))
json.dump(out, open(HERE + 'sept2022.json', 'w'), indent=1)
print([(o['name'], o.get('implied_mag_header_zp') and round(o['implied_mag_header_zp'], 2)) for o in out])
