"""24 arcsec stamps of every passing exposure, centred on the place of the final orbit; below each, one other-night exposure of the same place. stamps.py PASSES.json SINGLEDIR OUT.png"""
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates, gaussian_filter
R = json.load(open(sys.argv[1])); d = Path(sys.argv[2]); n = len(R); fig, ax = plt.subplots(4, 6, figsize=(12, 8.6))
def cut(ccd, ra, de):
    f = d / (ccd.replace(' ', '_') + '.fits')
    if not f.exists(): return None
    h = next(x for x in fits.open(f)[::-1] if x.data is not None and x.data.ndim == 2); g = np.arange(-12, 12.01, .3); E, N = np.meshgrid(g, g); x, y = WCS(h.header).all_world2pix(ra + E / 3600 / np.cos(np.radians(de)), de + N / 3600, 0); a = map_coordinates(np.nan_to_num(np.array(h.data, float)), [y, x], order=1, cval=np.nan); a = gaussian_filter(np.nan_to_num(a, nan=np.nanmedian(a)), 1.3); m = np.median(a); return (a - m) / (1.48 * np.median(abs(a - m)))
for i, r in enumerate(R):
    o = [t for t in r['others'] if (d / (t['ccd'].replace(' ', '_') + '.fits')).exists()]; o = max(o, key=lambda t: t['expected_sn']) if o else None
    for k, (c, t) in enumerate([(r['ccd'], f"{np.datetime64('1858-11-17') + int(r['mid'])}  {r['filt']}  S/N {r['peak']['sn']:.0f}"), (o['ccd'] if o else None, f"same place, {np.datetime64('1858-11-17') + int(o['mjd'])} {o['filt']}" if o else '')]):
        q = ax[2 * (i // 6) + k, i % 6]; a = cut(c, r['peak']['ra'], r['peak']['dec']) if c else None
        if a is not None: q.imshow(a, origin='lower', cmap='gray_r', vmin=-2, vmax=8, extent=(-12, 12, -12, 12)); q.add_patch(plt.Circle((0, 0), 2.5, fill=False, ec='C3', lw=1.2))
        q.invert_xaxis(); q.set_title(t, fontsize=8); q.set_xticks([]); q.set_yticks([])
fig.suptitle('A13: twelve exposures on nine nights (circles) and the same places on another night. 24 x 24 arcsec, north up, east left', fontsize=10); fig.tight_layout(); fig.savefig(sys.argv[3], dpi=95)
