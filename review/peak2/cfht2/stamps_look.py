"""Stamps, 14 arcsec across, centred on the rounded place (blue +). Pixel axes: +x is east, +y is south (flipped here so that north is up, east left)."""
import json, numpy as np, cfmeas as c, look
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
IM = json.load(open(c.HERE + 'images.json')); fig, ax = plt.subplots(2, 7, figsize=(21, 6.4))
for a in ax.flat: a.axis('off')
for a, r in zip(ax.flat, IM):
    E = c.exposure(r['obs'], r['ra'], r['dec']); h = 38; xi, yi = int(round(E.x0)), int(round(E.y0))
    s = E.sub[yi - h:yi + h + 1, xi - h:xi + h + 1]; sd = E.rms
    a.imshow(s, origin='upper', cmap='gray_r', vmin=-2 * sd, vmax=10 * sd, extent=[xi - h - .5, xi + h + .5, yi + h + .5, yi - h - .5]); a.invert_xaxis()
    a.plot([E.x0], [E.y0], '+', color='tab:blue', ms=12)
    a.add_patch(plt.Circle((E.x0, E.y0), 3 / c.PX, fill=False, color='tab:blue', lw=0.5))
    for ro in look.refs_of(r['obs']):
        R = c.exposure(ro, *look.place[ro]); x, y = R.sky2pix(r['ra'], r['dec'])
        for p in R.peaks(x, y, 7.0, 5.0):
            ra, de, _ = R.pix2sky(p[1], p[2]); tx, ty = E.sky2pix(ra[0], de[0]); a.add_patch(plt.Circle((tx, ty), 4, fill=False, color='tab:green', lw=0.8))
    a.set_title('%sp %s  %.4f  fwhm %.2f' % (r['obs'], E.band, E.mid_mjd, E.sig * 2.355 * c.PX), fontsize=9)
plt.tight_layout(); plt.savefig('/home/user/work-r/cfht2/out/look.png', dpi=60)
