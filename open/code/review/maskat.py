"""Reviewer: image and mask values around one place of one chip. maskat.py CHIP RA DEC OUT.png"""
import sys, os, gzip, numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c, ra, de, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; D = []
for kind in ('image', 'dq'):
    b = requests.get('https://www.legacysurvey.org/viewer/%s-data/ls-dr11/%s' % (kind, c), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=(10, 120)).content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; f = out + '.' + kind + '.fits'; open(f, 'wb').write(b); h = fits.open(f, memmap=False); D.append((h[-1].data.copy(), h[-1].header)); h.close(); os.remove(f)
a, q = D[0][0].astype(float), D[1][0]; x, y = WCS(D[0][1]).all_world2pix([[ra, de]], 0)[0]; i, j = int(round(x)), int(round(y)); s = a[j - 100:j + 101, i - 100:i + 101]; md = np.median(s[q[j - 100:j + 101, i - 100:i + 101] == 0]); sd = 1.4826 * np.median(abs(s[q[j - 100:j + 101, i - 100:i + 101] == 0] - md))
print(c, 'place at pixel %.1f %.1f, chip shape' % (x, y), a.shape, 'sky %.1f, pixel noise %.2f' % (md, sd)); np.set_printoptions(linewidth=200)
print('mask values, 15 x 15, rows from top (north side of the print is higher y):'); print(q[j - 7:j + 8, i - 7:i + 8][::-1])
print('image in units of the pixel noise:'); print(np.round((a[j - 7:j + 8, i - 7:i + 8][::-1] - md) / sd).astype(int))
u, n = np.unique(q[j - 40:j + 41, i - 40:i + 41], return_counts=True); print('mask values within 40 px:', dict(zip(u.tolist(), n.tolist())))
fig, ax = plt.subplots(1, 2, figsize=(7, 3.6)); t = a[j - 30:j + 31, i - 30:i + 31]; ax[0].imshow(t, origin='lower', cmap='gray', vmin=md - 2 * sd, vmax=md + 8 * sd); ax[0].set_title(c + ' image', fontsize=7); ax[1].imshow(q[j - 30:j + 31, i - 30:i + 31], origin='lower', cmap='viridis'); ax[1].set_title('mask', fontsize=7)
for b in ax: b.plot([30 + x - i], [30 + y - j], marker='o', mfc='none', mec='r', ms=16, mew=.6); b.set_xticks([]); b.set_yticks([])
fig.tight_layout(); fig.savefig(out, dpi=110)
