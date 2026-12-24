"""Reviewer: measure the claimed DECam sources on cutouts fetched by the reviewer (Data Lab cutout service)."""
import sys, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage as ndi
warnings.simplefilter('ignore')
D = '/home/user/data/fu/review_s32/cut/'
def load(fn):
    h = fits.open(D + fn); 
    for x in h:
        if x.data is not None and x.data.ndim == 2: return x.data.astype(float), x.header, h[0].header
def stats(a):
    v = a[np.isfinite(a)]; m = np.median(v); s = 1.4826 * np.median(abs(v - m))
    for _ in range(3): k = abs(v - m) < 3 * s; m = np.median(v[k]); s = np.std(v[k])
    return m, s
def cen(a, x0, y0, r=4):
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; k = (xx - x0) ** 2 + (yy - y0) ** 2 <= r * r; w = np.clip(a[k], 0, None)
    return (w * xx[k]).sum() / w.sum(), (w * yy[k]).sum() / w.sum()
def fwhm(a, x, y):
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; r = np.hypot(xx - x, yy - y); k = r < 6
    w = np.clip(a[k], 0, None); s2 = (w * r[k] ** 2).sum() / w.sum() / 2; return 2.355 * np.sqrt(s2)
def ap(a, x, y, r):
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; k = np.hypot(xx - x, yy - y) <= r; return a[k].sum(), k.sum()
def run(fn, ra, de, label):
    a, h, h0 = load(fn); w = WCS(h); m, s = stats(a); a = a - m
    keys = {k: h.get(k, h0.get(k)) for k in ('DETPOS', 'CCDNUM', 'MJD-OBS', 'EXPTIME', 'FILTER', 'MAGZERO', 'FWHM', 'DATE-OBS')}
    print('==', label, fn, a.shape, {k: (str(v)[:22]) for k, v in keys.items()}, 'sky sigma %.2f' % s)
    x0, y0 = w.all_world2pix(ra, de, 0)
    g = ndi.gaussian_filter(a, 1.7); sg = stats(g)[1]
    # highest smoothed peak within 3" (11.4 px) of the claimed place
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; k = np.hypot(xx - x0, yy - y0) < 11.4
    j = np.argmax(np.where(k, g, -1e9)); py, px = np.unravel_index(j, a.shape)
    cx, cy = cen(a, px, py); cx, cy = cen(a, cx, cy)
    r_, d_ = w.all_pix2world(cx, cy, 0); dE = (r_ - ra) * 3600 * np.cos(np.radians(de)); dN = (d_ - de) * 3600
    f, n = ap(a, cx, cy, 4.); sn = f / (s * np.sqrt(n)); F = fwhm(a, cx, cy)
    mz = keys['MAGZERO']; et = keys['EXPTIME']
    try: mag = float(mz) - 2.5 * np.log10(f / 0.85 / (float(et) if 'ooi' in fn or True else 1))
    except Exception: mag = np.nan
    print('  claimed place pix %.1f %.1f; peak within 3": smoothed S/N %.1f, aperture(r=4px) S/N %.1f, centroid RA %.6f Dec %.6f, minus claim E %+.2f" N %+.2f", moment FWHM %.1f px, mag(if MAGZERO per s) %.2f' % (x0, y0, g[py, px] / sg, sn, r_, d_, dE, dN, F, mag))
    # same statistic at the claimed place itself
    f2, n2 = ap(a, float(x0), float(y0), 4.); print('  aperture S/N exactly at claimed place %.1f' % (f2 / (s * np.sqrt(n2))))
    # stars for comparison, and how many peaks this high in the cutout
    lab, nl = ndi.label(g > 5 * sg); pk = ndi.maximum_position(g, lab, range(1, nl + 1)); F_ = []
    for (y, x) in pk:
        if 12 < x < a.shape[1] - 12 and 12 < y < a.shape[0] - 12 and 15 * sg < g[y, x] < 400 * sg:
            c = cen(a, x, y); F_.append(fwhm(a, *c))
    print('  peaks over 5 sigma (smoothed) in cutout: %d; moment FWHM of %d brighter compact ones: median %.1f px (%s)' % (nl, len(F_), np.median(F_) if F_ else np.nan, ' '.join('%.1f' % v for v in sorted(F_)[:12])))
    return r_, d_, keys
if __name__ == '__main__':
    run('a_181101a.fits', 74.091773, -3.547201, '1 Nov 2018 z 250 s')
    run('a_190915.fits', 77.205609, -0.394423, '15 Sep 2019 z 212 s')
    run('a_191009.fits', 77.029156, -0.696341, '9 Oct 2019 r 50 s')
    run('a_191009_other190222.fits', 77.029156, -0.696341, 'OTHER NIGHT 22 Feb 2019 z at the 9 Oct place')
