"""A doubt outside the rules: the other Pan-STARRS warps of the night of an accepted one. PSF-matched S/N at the place that the orbit gives for each image.
python -I twin.py CODE SPLITS_FOLDER SPLITS_CACHE FILE.psv WARP.fits ...   (warps: ps1images.stsci.edu)"""
import sys, os; sys.path.insert(0, sys.argv[1]); os.environ['SPLITS'], os.environ['SPLITS_CACHE'] = sys.argv[2:4]
import numpy as np, run_splits as R
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import shift as SH, maximum_filter; from scipy.signal import fftconvolve
P = [p for p in R.read(sys.argv[4]) if not (p['stn'] == 'F51' and p['obsTime'][:10] == '2012-10-24')]; s = R.make(P); p, c, _ = s.fit(); REF = None
print('orbit without the 2012 position, chi2 %.1f' % c)
for f in sys.argv[5:]:
    H = next(h for h in fits.open(f) if h.data is not None and h.data.ndim == 2); h = H.header; d = H.data.astype(float); mid = Time(h['MJD-OBS'], format='mjd', scale='tai') + h['EXPTIME'] / 2 / 86400; utc = mid.utc.isot
    t = R.S.Obj([utc], ['F51'], [0.], [0.], [1.], [1.], t0=s.t0); u = R.S.model(p, s.F, s.o0, s.k0, t.jd, t.obs, R.S.PT, R.S.PP, R.S.MASS)[0]; ra, de = np.degrees(np.arctan2(u[1], u[0])) % 360, np.degrees(np.arcsin(u[2]))
    if 'BSOFTEN' in h: v = d * np.log(10) / 2.5; d = h['BOFFSET'] + h['BSOFTEN'] * (np.exp(v) - np.exp(-v))
    x0, y0 = map(float, WCS(h).all_world2pix(ra, de, 0)); a, b = int(round(x0)), int(round(y0)); n = 700; ya, xa = max(0, b - n), max(0, a - n); d = d[ya:b + n, xa:a + n]; x0 -= xa; y0 -= ya; bad = ~np.isfinite(d)
    print(f.split('/')[-1], utc, 'exp', h['EXPTIME'], 'place %.6f %.6f' % (ra, de), 'masked within 3 pixels:', int(bad[int(y0) - 3:int(y0) + 4, int(x0) - 3:int(x0) + 4].sum()), 'of 49')
    med = np.nanmedian(d); sd0 = 1.4826 * np.nanmedian(abs(d - med)); g = np.where(bad, 0., d - med); pk = (g == maximum_filter(g, 15)) & (g > 40 * sd0) & (g < np.nanmax(g) * .5); L = []
    for y, x in np.argwhere(pk):
        if 15 < y < g.shape[0] - 15 and 15 < x < g.shape[1] - 15 and not bad[y - 9:y + 10, x - 9:x + 10].any():
            q = g[y - 10:y + 11, x - 10:x + 11]; w = q[5:16, 5:16].clip(0); yy, xx = np.mgrid[-5:6, -5:6]; cy, cx = (w * yy).sum() / w.sum(), (w * xx).sum() / w.sum(); L.append(SH(q, (-cy, -cx), order=3) / q[5:16, 5:16].sum())
    psf = np.median(L, 0)[3:18, 3:18]; psf -= np.median(np.r_[psf[0], psf[-1], psf[:, 0], psf[:, -1]]); psf /= psf.sum()
    # local background is taken out with the filter's own mean; weight zero on masked pixels
    k = psf[::-1, ::-1]; G = (~bad).astype(float); num = fftconvolve(np.where(bad, 0, g.clip(-1e9, 30 * sd0)), k, 'same'); den = fftconvolve(G, k ** 2, 'same'); F = num / np.maximum(den, 1e-9); good = fftconvolve(G, np.ones_like(k), 'same') > .95 * k.size
    rng = np.random.default_rng(1); B = []
    while len(B) < 800:
        y, x = rng.integers(20, g.shape[0] - 20), rng.integers(20, g.shape[1] - 20)
        if good[y, x] and np.hypot(y - y0, x - x0) > 20: B.append(F[y, x])
    B = np.array(B); m = np.median(B); sd = 1.4826 * np.median(abs(B - m)); sn = (F - m) / sd; r = 6; Y, X = np.mgrid[-r:r + 1, -r:r + 1]; w = sn[int(round(y0)) - r:int(round(y0)) + r + 1, int(round(x0)) - r:int(round(x0)) + r + 1]; near = np.hypot(X, Y) <= 4; j = np.argmax(np.where(near, w, -9)); lim = sd / h['EXPTIME']
    if '55109' in f: REF = (w.ravel()[j] * sd / h['EXPTIME'])
    print('  stars %d, S/N at the place %.1f, largest within 1 arcsec %.1f (%.2f arcsec off); 5-sigma limit mag %.2f' % (len(L), w[r, r], w.ravel()[j], .25 * np.hypot(X.ravel()[j], Y.ravel()[j]), 25 - 2.5 * np.log10(5 * lim)), '' if REF is None else '; an object as bright as in 55109 would have S/N %.1f' % (REF / lim))
