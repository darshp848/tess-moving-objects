"""95% and 99% region of the orbit cloud in one image, as a density map on a 1 arcsec grid (2 arcsec smoothing added for star positions)."""
from orb import *; from astropy.time import Time; from scipy.ndimage import gaussian_filter
IM = {'180922z': ('decam-776386-N9', '2018-09-22T06:27:24'), '181019z': ('decam-785053-N26', '2018-10-19T05:41:43')}
_c = None
def region(mjd, site='decam', n=20000, half=None):
    global _c
    if _c is None: _c = cloud(track(), n, seed=5)
    D, P, el = _c; s = sky(D, P, [mjd], site)[:, 0]; c = np.median(s, 0); cd = np.cos(np.radians(c[1]))
    xy = (s - c) * 3600 * [cd, 1]; h = half or int(np.abs(xy).max() + 15)
    H = np.histogram2d(xy[:, 1], xy[:, 0], bins=np.arange(-h - .5, h + 1))[0]; H = gaussian_filter(H, 2.); H /= H.sum()
    o = np.sort(H.ravel())[::-1]; cs = np.cumsum(o); L = {q: o[np.searchsorted(cs, q)] for q in (.95, .99)}
    return c, H, L, h, xy, el
if __name__ == '__main__':
    for k, (ccd, t) in IM.items():
        c, H, L, h, xy, el = region(Time(t).mjd); print(k, ccd, t, 'median', c.round(5), 'area 95/99 (sq arcsec)', (H >= L[.95]).sum(), (H >= L[.99]).sum())
        yy, xx = np.where(H >= L[.95]); print('  95% box E', xx.min() - h, xx.max() - h, 'N', yy.min() - h, yy.max() - h)
        for a, b in ((4, 6), (6, 8), (8, 10), (10, 12), (12, 15)):
            m = (el[:, 0] > a) & (el[:, 0] < b); print('  dist', a, b, 'E,N mean', xy[m].mean(0).round(1), 'sd', xy[m].std(0).round(1))
