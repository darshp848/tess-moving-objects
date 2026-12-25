#!/usr/bin/env python3
"""Quick look at the trailed field: star stamps and the two places, same scale. Usage: cfht_look.py <base> <png>"""
import sys, json
import numpy as np
from astropy.io import fits
from scipy import ndimage
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
base = sys.argv[1]
res = {e['id']: e for e in json.load(open(base + '/out1.json'))}
fig, ax = plt.subplots(2, 5, figsize=(15, 6))
for r, (fn, pid) in enumerate([('1534609p', 'M12'), ('1534610p', 'M30')]):
    d = fits.open(base + '/data/%s.fits' % fn)[-1].data.astype(float)
    e = res[pid]
    x, y = e['x_pix_given'], e['y_pix_given']
    h = 40
    c = d[int(y) - h:int(y) + h + 1, int(x) - h:int(x) + h + 1]
    m = np.median(c); s = 1.48 * np.median(abs(c - m))
    ax[r, 0].imshow(c, origin='lower', cmap='gray_r', vmin=m - 2 * s, vmax=m + 6 * s); ax[r, 0].set_title('%s %s given place at centre, 81 px' % (pid, fn))
    for sc in e['sources']:
        ax[r, 0].plot(sc['x_pix'] - int(x) + h, sc['y_pix'] - int(y) + h, 'r+', ms=12, mew=0.5)
    ax[r, 1].imshow(ndimage.gaussian_filter(c, 1.5), origin='lower', cmap='gray_r', vmin=m - 1 * s, vmax=m + 3 * s); ax[r, 1].set_title('smoothed')
    # stars: brightest non saturated peaks
    sb = ndimage.gaussian_filter(d - np.median(d), 2)
    mx = ndimage.maximum_filter(sb, 41)
    pk = np.where((sb == mx) & (sb > 30 * s / 4) & (sb < 3000))
    o = np.argsort(-sb[pk])
    k = 0
    for j in o:
        yy, xx = pk[0][j], pk[1][j]
        if yy < h or xx < h or yy > d.shape[0] - h - 1 or xx > d.shape[1] - h - 1: continue
        cc = d[yy - h:yy + h + 1, xx - h:xx + h + 1]
        if cc.max() > 30000 or cc.min() == 0: continue
        mm = np.median(cc)
        ax[r, 2 + k].imshow(cc, origin='lower', cmap='gray_r', vmin=mm - 2 * s, vmax=mm + (cc.max() - mm) * 0.5); ax[r, 2 + k].set_title('star at %d %d peak %.0f' % (xx, yy, cc.max() - mm))
        k += 1
        if k == 3: break
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=60)
