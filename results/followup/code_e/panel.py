"""panel.py out.png LIST : for each detection the image and the deepest other-night image of the same CCD area."""
import sys, numpy as np, pix, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
L = [l.split() for l in open(sys.argv[2])]; f, ax = plt.subplots(2, len(L), figsize=(1.9 * len(L), 4.2), squeeze=False)
def other(nm, ra, de):
    for i, (y, c, b) in sorted(pix.lst(ra, de).items(), key=lambda q: q[1][2] != nm[-1]):
        if i[4:10] == nm.split('_')[-2].replace('-', '')[2:]: continue
        try: q = pix.cut(y, c, ra, de, 45)
        except Exception: continue
        if q is None: continue
        s, x, z = q[:3]
        if 20 < x < s.shape[1] - 20 and 20 < z < s.shape[0] - 20 and (s[int(z) - 15:int(z) + 15, int(x) - 15:int(x) + 15] != 0).all(): return y, c, i[4:10] + ' ' + b
    return y, c, 'none'
for j, (nm, y, c, b, ra, de, *_) in enumerate(L):
    y2, c2, t2 = other(nm, float(ra), float(de))
    for a, (Y, K, t) in zip(ax[:, j], ((y, c, nm), (y2, c2, t2))):
        q = pix.cut(Y, K, float(ra), float(de), 45)
        if q is None: a.axis('off'); continue
        s, x, z, w, *_ = q; o = s[s != 0]; m = np.median(o); d = 1.48 * np.median(abs(o - m)); W = np.array(w.pixel_scale_matrix); a.imshow(gaussian_filter(s, .8), vmin=m - 2 * d, vmax=m + 6 * d, cmap='gray', origin='lower'); a.plot(x, z, 'o', mfc='none', mec='r', ms=15); a.set_title(t, fontsize=7); a.set_xticks([]); a.set_yticks([]); a.set_xlim(x - 38, x + 38); a.set_ylim(z - 38, z + 38)
f.tight_layout(); f.savefig(sys.argv[1], dpi=90)
