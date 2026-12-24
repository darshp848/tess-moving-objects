"""Blind measurement of the six p3 images. Usage: run_measure.py [index ...]"""
import sys, numpy as np
import common
from common import measure, fetch
for i in ([int(a) for a in sys.argv[1:]] or range(len(fetch.IMAGES))):
    try: o = measure.main(i)
    except Exception as e: print('==', fetch.IMAGES[i][1], 'FAILED', repr(e)[:200], flush=True); continue
    print('==', o['object'], o['exposure'], o['ccd'], o['filter'], 'mid', o['mid_utc'], 'exptime', o['exptime_s'], 'psf sig %.2f' % o['psf_sigma_px'], 'gaia', o['n_gaia_matched'], flush=True)
    print('   peaks:', [(round(p['sn_smoothed'], 1), round(p['dist_arcsec'], 2)) for p in o['peaks_in_5arcsec']], 'found', o.get('found'), o.get('why', ''))
    if o.get('found'):
        f = o['fit']; b = o['ties']['B6']; c = np.cos(np.radians(b['dec']))
        print('   xy %.2f %.2f S/N %.1f edge %.0f px  RA %.6f Dec %.6f  n %d  offset from rounded place %+.2f %+.2f  phot %s' % (f['x'], f['y'], o['sn'], o['edge_dist_px'], b['ra'], b['dec'], b['n'],
              (b['ra'] - o['pred_radec'][0]) * c * 3600, (b['dec'] - o['pred_radec'][1]) * 3600, o['phot'].get('mag', o['phot'].get('error', ''))[:60] if isinstance(o['phot'].get('mag', ''), str) else round(o['phot']['mag'], 2)), flush=True)
