"""p2 2019-08-20, expnum 888472 CCD N1: source about 12.5 px from the CCD edge, inside the columns (0-13) flagged as edge in the
data-quality mask. Same code as measure.py, but the edge flag (bit 1) of columns 0-13 is ignored. See rules.txt addendum."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure, fetch
idx = [i for i, t in enumerate(fetch.IMAGES) if t[3] == 888472][0]
_run = measure.run
def run(i):
    L = _run(i); bad = L['bad'].copy(); dq = L['dq']
    bad[:, :14] = ((dq[:, :14] & ~1) != 0) | ~np.isfinite(L['raw'][:, :14])
    # background-subtracted image must hold the real pixels in those columns (run() replaced masked pixels by the median)
    sub = L['sub'].copy(); sub[:, :14] = L['raw'][:, :14] - L['bkg'].back()[:, :14]
    L['bad'] = bad; L['sub'] = sub; L['warn'].append('object about 12.5 px from the CCD edge, inside columns 0-13 flagged as edge in the data-quality mask; the edge flag was ignored for the object fit; edge distortion not calibrated')
    return L
measure.run = run
o = measure.main(idx)
print(o['peaks_in_5arcsec'], o.get('found'), o.get('why'))
if o.get('found'):
    f = o['fit']; b = o['ties']['B6']; print('xy %.2f %.2f +- %.2f %.2f S/N %.1f' % (f['x'], f['y'], f['ex'], f['ey'], o['sn']), 'RA Dec %.6f %.6f' % (b['ra'], b['dec']), 'inj', o['injection'])
    for k, t in o['ties'].items(): print(k, '%.6f %.6f n %d' % (t['ra'], t['dec'], t['n']))
