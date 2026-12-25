"""Stamps of the lead's DECam places: measured image and other-night images, 16 arcsec wide, header WCS. Usage: decamA_stamps.py DATADIR OUT.json CFG.json PNG"""
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits; from astropy.wcs import WCS
D = sys.argv[1] + '/'; O = {o['id']: o for o in json.load(open(sys.argv[2]))}; cfg = json.load(open(sys.argv[3])); rows = [(p, g) for g in cfg for p in g['places']]
fig, ax = plt.subplots(len(rows), 6, figsize=(12, 2 * len(rows)))
for r, (p, g) in enumerate(rows):
    o = O[p['id']]; ra, de = (o['ra_deg'], o['dec_deg']) if o.get('ra_deg') else (p['ra_deg'], p['dec_deg'])
    for k, c in enumerate([g['chip']] + g['others']):
        a = ax[r, k]; a.set_xticks([]); a.set_yticks([]); h = fits.open(D + '%s_%s_%s_image.fits' % tuple(c)); w = WCS(h[1].header); x, y = w.all_world2pix(ra, de, 0); x, y = int(round(float(x))), int(round(float(y))); n = 30
        if not (n < x < h[1].data.shape[1] - n and n < y < h[1].data.shape[0] - n): a.set_title('%s %s off chip' % (c[1], c[2]), fontsize=7); continue
        st = h[1].data[y - n:y + n + 1, x - n:x + n + 1]; m = np.nanmedian(st); s = 1.4826 * np.nanmedian(np.abs(st - m))
        a.imshow(st, origin='lower', vmin=m - 2 * s, vmax=m + 8 * s, cmap='gray'); a.add_patch(plt.Circle((n, n), 3 / 0.2626, fill=False, color='c', lw=0.6))
        a.set_title(('%s %s: ' % (p['id'], o['label']) if k == 0 else '') + '%s %s %s %s' % (c[1], c[2], h[0].header['FILTER'][:2].strip(), h[0].header['DATE-OBS'][:10]), fontsize=7)
plt.tight_layout(); plt.savefig(sys.argv[4], dpi=70)
