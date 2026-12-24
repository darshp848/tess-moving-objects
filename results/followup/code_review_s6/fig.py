import numpy as np, warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits; from astropy.wcs import WCS
D = '/home/user/data/fu/review_s6/'; P = [(86.0197066, 11.5984185), (85.9705372, 11.6095807)]
fig, ax = plt.subplots(3, 4, figsize=(13, 10))
ims = [('c4d_190111_024313_ooi', '11 Jan 2019, 450 s'), ('c4d_190112_024202_ooi', '12 Jan 2019, 520 s'), ('c4d_170221_020236_ooi', '21 Feb 2017, 150 s')]
for k, c in enumerate(P):
    for j, (n, t) in enumerate(ims):
        h = fits.open(D + 'decam/' + n + '.fits')[0]; w = WCS(h.header); x, y = map(float, w.all_world2pix(c[0], c[1], 0)); X, Y = int(round(x)), int(round(y)); d = h.data[Y - 38:Y + 39, X - 38:X + 39].astype(float); d = d - np.median(d); s = 1.4826 * np.median(np.abs(d)); a = ax[k, j]
        a.imshow(d, origin='lower', cmap='gray_r', vmin=-2 * s, vmax=10 * s, extent=[-10, 10, -10, 10]); a.plot([-6, -3], [0, 0], 'r-', lw=1); a.plot([0, 0], [-6, -3], 'r-', lw=1); a.set_title(f'DECam VR {t}\nplace of {["11", "12"][k]} Jan 2019', fontsize=9)
    ax[k, 3].axis('off')
ax[0, 3].text(0, .5, 'Reviewer figure. Image axes are CCD axes\n(x about north, y about east), arcsec.\nRed ticks point at the measured place.\nThe source is there on one night only\nand absent in 2017 (5 sigma depth\nabout 24.4 to 24.6 in all four images).', fontsize=9, va='center')
for j, (s, t) in enumerate((('2122', 'ZTF Sep 2021 to Apr 2022, 68 images'), ('2223', 'ZTF Sep 2022 to Apr 2023, 106 images'), ('2021', 'ZTF Sep 2020 to Apr 2021, 218 images\n(season used by worker D)'))):
    z = np.load(D + f'misc/stack_{s}.npz'); SN = z['SN']; lam = z['lam']; pp = z['perp']; a = ax[2, j]; g = np.abs(pp) <= 100
    a.imshow(SN[:, g].T, origin='lower', aspect='auto', cmap='gray_r', vmin=-3, vmax=8, extent=[lam[0], lam[-1], -100, 100]); a.set_xlabel('place along the line of orbits (sigma of my 6-position fit)', fontsize=8); a.set_ylabel('shift across the line (arcsec)', fontsize=8); i = np.unravel_index(SN.argmax(), SN.shape); a.set_title(f'{t}\nhighest S/N {SN.max():.1f} at {lam[i[0]]:.3f}, {pp[i[1]]:.1f}"', fontsize=9); a.plot([lam[i[0]]], [pp[i[1]]], 'o', mfc='none', mec='r', ms=14)
z = np.load(D + 'misc/stack_2223.npz'); SN = z['SN']; lam = z['lam']; pp = z['perp']; i = np.unravel_index(SN.argmax(), SN.shape); a = ax[2, 3]; sl = slice(i[0] - 40, i[0] + 41); g = np.abs(pp) <= 20
a.imshow(SN[sl][:, g].T, origin='lower', aspect='auto', cmap='gray_r', vmin=-3, vmax=10, extent=[lam[sl][0], lam[sl][-1], -20, 20]); a.set_title('2022-23, close-up of the peak', fontsize=9); a.set_xlabel('place along the line (sigma)', fontsize=8)
for a in ax.flat: a.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig('/home/user/tess-moving-objects/results/followup/s6_1_4_960_1072_review.png', dpi=75)
