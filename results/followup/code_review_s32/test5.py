"""Reviewer's extra prediction (rule in the review file, section 5): unused DECam nights."""
import json, numpy as np, warnings
from scipy import ndimage as ndi
from astropy.wcs import WCS
import meas, pred5
warnings.simplefilter('ignore')
EXP = dict(r=22.6, g=23.2, z=22.2)
def stat(a, g, x0, y0, R, s):
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; k = np.hypot(xx - x0, yy - y0) <= R + .5
    if not k.any(): return None
    j = np.argmax(np.where(k, g, -1e9)); py, px = np.unravel_index(j, a.shape)
    if not (6 <= px < a.shape[1] - 6 and 6 <= py < a.shape[0] - 6): return None
    cx, cy = meas.cen(a, px, py); cx, cy = meas.cen(a, cx, cy); f, n = meas.ap(a, cx, cy, 4.); return f / (s * np.sqrt(n)), cx, cy, f
for fn, band, R in (('b_181005a_g.fits', 'g', 1.), ('b_181005b_r.fits', 'r', 1.), ('b_181005c_r.fits', 'r', 1.), ('b_181005d_g.fits', 'g', 1.), ('b_181007a_r_50.fits', 'r', 1.), ('b_181007b_g_50.fits', 'g', 1.), ('b_191008_r.fits', 'r', .5)):
    a, h, h0 = meas.load(fn); K = lambda k: h.get(k, h0.get(k)); w = WCS(h); bad = ~np.isfinite(a) | (a == 0); m, s = meas.stats(a[~bad]); a = np.where(bad, 0, a - m)
    mjd = float(K('MJD-OBS')) + float(K('EXPTIME')) / 2 / 86400; ra, de, sp = pred5.at(mjd); x0, y0 = map(float, w.all_world2pix(ra, de, 0)); ny, nx = a.shape
    edge = min([v for v, full in ((x0, nx >= 270), (nx - 1 - x0, nx >= 270), (y0, ny >= 270), (ny - 1 - y0, ny >= 270)) if not full] or [999])
    inside = 0 <= x0 < nx and 0 <= y0 < ny; fw = float(K('FWHM') or 4.5); apc = 1 - 2 ** (-(8 / fw) ** 2); depth = float(K('MAGZERO')) - 2.5 * np.log10(5 * s * np.sqrt(49) / apc)
    print('== %s %s %s filter %s exp %s s, mid MJD %.6f, predicted RA %.6f Dec %.6f, cutout %dx%d, place at pix %.1f %.1f, %s px from a CCD edge, seeing %.1f px, 5-sigma depth %.2f (needed %.2f)' % (fn, K('DETPOS'), K('DATE-OBS')[:19], str(K('FILTER'))[:1], K('EXPTIME'), mjd, ra, de, nx, ny, x0, y0, ('%.0f' % edge) if edge < 999 else 'over 100', fw, depth, EXP[band] + .3))
    counts = inside and edge >= 10 and depth >= EXP[band] + .3 and not bad[int(round(y0)), int(round(x0))]
    if not inside: print('   place not on this cutout: does not count'); continue
    g = ndi.gaussian_filter(a, 1.7); Rp = R / 0.263; t = stat(a, g, x0, y0, Rp, s); f0, n0 = meas.ap(a, x0, y0, 4.)
    if t:
        sn, cx, cy, f = t; r_, d_ = w.all_pix2world(cx, cy, 0); off = np.hypot((r_ - ra) * np.cos(np.radians(de)), d_ - de) * 3600
        print('   COUNTS: %s. S/N at the exact place %.1f; best within %.1f": S/N %.1f at RA %.6f Dec %.6f, %.2f" from the prediction (E %+.2f N %+.2f), width %.1f px, mag %.2f' % (counts, f0 / (s * np.sqrt(n0)), R, sn, r_, d_, off, (r_ - ra) * np.cos(np.radians(de)) * 3600, (d_ - de) * 3600, meas.fwhm(a, cx, cy), float(K('MAGZERO')) - 2.5 * np.log10(max(f, 1e-9) / apc)))
    else: print('   COUNTS: %s. no measure (edge)' % counts)
    rng = np.random.default_rng(7); hit = tot = 0
    for _ in range(300):
        x, y = rng.uniform(15, nx - 15), rng.uniform(15, ny - 15); q = stat(a, g, x, y, Rp, s)
        if q is None: continue
        tot += 1; hit += q[0] >= 4 and np.hypot(q[1] - x, q[2] - y) <= Rp
    print('   random places with S/N >= 4 within the radius: %d of %d' % (hit, tot))
