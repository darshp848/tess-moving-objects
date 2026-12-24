"""Reviewer 2: picture of my cutouts: each row one night; left the exposure with the source, then the other-night images of the same sky place (16 arcsec boxes)."""
import json, glob, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
E = ['c4d_190626_080747', 'c4d_191001_014057', 'c4d_201107_021140', 'c4d_211118_012636', 'c4d_221029_035140']; n = 7
f, ax = plt.subplots(len(E), n, figsize=(1.5 * n, 1.62 * len(E)))
for r, e in enumerate(E):
    z = np.load('/root/work/g_rev2/pix_%s.npz' % e); J = json.load(open('/root/work/g_rev2/pix_%s.json' % e)); ks = ['this'] + [k for k in z.files if k != 'this'][-(n - 1):]
    for c in range(n):
        a = ax[r, c]; a.set_xticks([]); a.set_yticks([])
        if c >= len(ks): a.axis('off'); continue
        s = z[ks[c]]; m = np.nanmedian(s); d = 1.48 * np.nanmedian(abs(s - m)); a.imshow(gaussian_filter(np.nan_to_num(s, nan=m), .7), vmin=m - 2 * d, vmax=m + 6 * d, cmap='gray', origin='lower'); a.plot(30, 30, 'o', mfc='none', mec='r' if c == 0 else 'c', ms=17, mew=.7)
        a.set_title((e[4:] + ' ' + J['band'] + ' S/N %.0f' % J['sn']) if c == 0 else ks[c][4:], fontsize=6, color='r' if c == 0 else 'k')
f.suptitle('S28 1-3 object, reviewer 2 cutouts (16 arcsec): left = night with the source, right = same sky place on other nights', fontsize=7); f.tight_layout(); f.savefig('/home/user/tess-moving-objects/results/followup/s0028_review_G.png', dpi=60)
