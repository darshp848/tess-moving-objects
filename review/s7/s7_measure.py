"""S7 1-4 object: measure the reachable images at the given places with the peak 3 code (measure.py in this directory).
The place given by the coordinator stands in for an orbit prediction. Local chips have no data-quality mask."""
import sys, os, json, numpy as np
from astropy.io import fits
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import fetch, measure
_dq = measure.dq_file
def dq_file(expnum, ccd, layer):
    if not layer.startswith('/'): return _dq(expnum, ccd, layer)
    f = fetch.D + f'dqzero-{expnum}-{ccd}.fits'
    if not os.path.exists(f): fits.PrimaryHDU(np.zeros(fits.open(layer)[1].data.shape, np.int16)).writeto(f)
    return f
measure.dq_file = dq_file
_run = measure.run
def run(idx):
    t = fetch.IMAGES[idx]; place = t[5]
    measure.orbit.predict = lambda jd, **k: (np.array([place[0]]), np.array([place[1]]), np.array([np.nan]))
    fetch_images = fetch.IMAGES; fetch.IMAGES = [x[:5] for x in fetch_images]
    try: return _run(idx)
    finally: fetch.IMAGES = fetch_images
measure.run = run
if __name__ == '__main__':
    for i in ([int(a) for a in sys.argv[1:]] or range(len(fetch.IMAGES))):
        try: o = measure.main(i)
        except Exception as e:
            print('== image', i, fetch.IMAGES[i][:5], 'FAILED:', str(e)[:200], flush=True); continue
        m = json.load(open(measure.OUT + f'meas_{o["expnum"]}.json'))
        # star-like test: free-width fit of the object
        if o.get('found'):
            L = run(i); f = o['fit']
            ff = measure.gfit(L['sub'], L['bad'], f['x'], f['y'], L['sig'], o['local_rms'], L['gain'], half=int(np.ceil(4 * L['sig'])), free_sig=True, lock=3.0)
            m['free_width_sigma_px'] = ff and ff['sig']; m['free_width_err_px'] = ff and float(np.sqrt(max(ff['eamp'], 0)) * 0) ; m['width_ratio'] = ff and ff['sig'] / L['sig']
            m['masked_px_in_core'] = int(L['bad'][int(round(f['y'])) - 3:int(round(f['y'])) + 4, int(round(f['x'])) - 3:int(round(f['x'])) + 4].sum())
            json.dump(m, open(measure.OUT + f'meas_{o["expnum"]}.json', 'w'), indent=1, default=float)
        print('==', o['exposure'], o['ccd'], o['filter'], 'mid', o['mid_utc'], 'psf sig %.2f' % o['psf_sigma_px'], 'gaia', o['n_gaia_matched'], 'wcs', o['header_wcscal'], np.round(o['header_wcs_offset_px'], 2), flush=True)
        print('   peaks in %.1f arcsec:' % measure.SEARCH_R, [(round(p['sn_smoothed'], 1), round(p['dist_arcsec'], 2)) for p in o['peaks_in_search']], 'found', o.get('found'), o.get('why', ''))
        if o.get('found'):
            f = o['fit']; b = o['ties']['B6']; c = np.cos(np.radians(b['dec']))
            print('   xy %.2f %.2f +- %.2f %.2f, S/N %.1f, edge %.0f px, width ratio %s, masked core px %d, inj %s' % (f['x'], f['y'], f['ex'], f['ey'], o['sn'], o['edge_dist_px'], m['width_ratio'] and round(m['width_ratio'], 2), m['masked_px_in_core'], o['injection'] and (round(o['injection']['sx'], 2), round(o['injection']['sy'], 2))))
            for kn, t in o['ties'].items():
                print('   %-9s %.6f %+.6f d %+.3f %+.3f n %d rms %.3f %.3f tie %.3f' % (kn, t['ra'], t['dec'], (t['ra'] - b['ra']) * c * 3600, (t['dec'] - b['dec']) * 3600, t['n'], t['rms_xi'], t['rms_eta'], t['tie_err']))
            print('   minus given place: %+.2f %+.2f arcsec; phot' % ((b['ra'] - o['pred_radec'][0]) * c * 3600, (b['dec'] - o['pred_radec'][1]) * 3600), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in o['phot'].items() if k != 'tied_to'})
