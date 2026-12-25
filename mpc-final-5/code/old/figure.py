"""Stamps of the four old positions, and the same place in Legacy Surveys DR10 (2013 to 2024). figure.py OUT.png (env S)"""
import os, sys, numpy as np, warnings; warnings.filterwarnings('ignore'); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates, gaussian_filter
S = os.environ['S']; P = [('sdss-1659-2-158-r', 328.6858762, -8.5431503, 'Sloan r, 3 Sep 2000', 'sdss2000', .396), ('sdss-1659-2-158-g', 328.6857728, -8.5430798, 'Sloan g, 3 Sep 2000', 'sdss2000', .396), ('cfht-602494', 329.3663958, -7.5781748, 'CFHT R, 11 Sep 2001', 'cfht2001', .206), ('cfht-602495', 329.3663498, -7.5781756, 'CFHT B, 198 s later', 'cfht2001', .206), ('sdss-2576-5-52-r', 329.2276249, -7.6197793, 'Sloan r, 19 Sep 2001', 'sdss2001', .396)]
fig, ax = plt.subplots(2, 5, figsize=(12.5, 5.4)); g = np.linspace(-12, 12, 121); E, N = np.meshgrid(g, g)
def cut(d, w, ra, de, sm): r = ra + E / 3600 / np.cos(np.radians(de)); x, y = w.all_world2pix(r.ravel(), (de + N / 3600).ravel(), 0); return map_coordinates(gaussian_filter(np.nan_to_num(d.astype(float)), sm), [y, x], order=1).reshape(E.shape)
for k, (n, ra, de, t, c, px) in enumerate(P):
    h = fits.open(f'{S}/old/{n}.fits')[0]; a = cut(h.data, WCS(h.header), ra, de, .4 / px); q = fits.open(f'{S}/dl/cut_{c}_ls-dr10.fits')[0]; b = cut(q.data[1], WCS(q.header).celestial, ra, de, .8)
    for z, im, tt in ((0, a, t), (1, b, 'same place, r, 2013 to 2024')):
        m = np.median(im); s = 1.4826 * np.median(abs(im - m)); ax[z, k].imshow(im, origin='lower', extent=(-12, 12, -12, 12), vmin=m - 2 * s, vmax=m + 9 * s, cmap='gray_r'); ax[z, k].add_patch(plt.Circle((0, 0), 1.5, fill=False, ec='tab:red', lw=1.2)); ax[z, k].set_title(tt, fontsize=9); ax[z, k].set_xlim(12, -12); ax[z, k].tick_params(labelsize=7)
ax[0, 0].set_ylabel('north, arcsec', fontsize=8); ax[1, 0].set_ylabel('north, arcsec', fontsize=8); [x.set_xlabel('east, arcsec', fontsize=8) for x in ax[1]]; fig.tight_layout(); fig.savefig(sys.argv[1], dpi=85)
