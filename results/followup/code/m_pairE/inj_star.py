import numpy as np
from scipy.ndimage import shift as sh
def star(c, cat, mb, cd):
    """median star stamp, scaled to matched-filter flux 1"""
    x, y = c.pix(cat['ra'], cat['dec']); mg = cat[mb]; ok = (cat['type'] == 'PSF') & (mg > 17) & (mg < 19.5) & (x > 25) & (x < c.a.shape[1] - 26) & (y > 25) & (y < c.a.shape[0] - 26); S = []
    for i in np.where(ok)[0]:
        g = c.gfit(x[i], y[i]); r = np.hypot((cat['ra'] - cat['ra'][i]) * cd, cat['dec'] - cat['dec'][i]) * 3600
        if not g or ((r < 7) & (cat['mag_any'] < mg[i] + 3.5)).sum() != 1: continue
        jx, jy = int(round(g[0])), int(round(g[1])); t = c.d[jy - 14:jy + 15, jx - 14:jx + 15]
        if t.shape != (29, 29) or c.bad[jy - 14:jy + 15, jx - 14:jx + 15].any(): continue
        S.append(sh(t, (jy - g[1], jx - g[0]), order=3) / c.flux(g[0], g[1]))
    return np.median(S, 0), len(S)
