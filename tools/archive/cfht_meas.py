"""S/N at the predicted place in CFHT cutouts. python cfht_meas.py ORBIT.json id ..."""
import sys, json, numpy as np, places, ls1, hunt, eph, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, uniform_filter
warnings.filterwarnings('ignore'); o = json.load(open(sys.argv[1]))
def seeing(im, x, y):
    f = []
    for a, b in zip(x, y):
        if 15 < a < im.shape[1] - 16 and 15 < b < im.shape[0] - 16:
            a, b = int(round(a)), int(round(b)); s = im[b - 12:b + 13, a - 12:a + 13]; s = s - np.median(np.r_[s[0], s[-1], s[:, 0], s[:, -1]]); yy, xx = np.mgrid[-12:13, -12:13]; s2 = 6.; cx = cy = 0.
            if s[8:17, 8:17].max() > 40000: continue
            for _ in range(40):
                w = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / 2 / s2) * s; t = w.sum()
                if t <= 0: break
                cx += (w * (xx - cx)).sum() / t * 1.5; cy += (w * (yy - cy)).sum() / t * 1.5; m = (w * ((xx - cx) ** 2 + (yy - cy) ** 2)).sum() / t / 2; s2 = np.clip(1 / max(1 / m - 1 / s2, 1e-3), 1, 40) * .5 + s2 * .5
            if t > 0 and np.hypot(cx, cy) < 8: f.append((2.355 * s2 ** .5, cx, cy))
    return np.array(f)
for i in sys.argv[2:]:
    H = fits.open(f'{ls1.SP}/cfht/{i}.fits'); h0 = next(h.header for h in H if h.header.get('MJD-OBS')); mid = h0['MJD-OBS'] + h0['EXPTIME'] / 172800; p = places.places(o, [(mid + 2400000.5, '568')])[0]; C = np.array(p['cov']) + np.eye(2) * .3 ** 2; iv = np.linalg.inv(C)
    for h in H:
        if h.data is None: continue
        w = WCS(h.header); a = np.asarray(h.data, float); x, y = map(float, w.all_world2pix(p['ra'], p['dec'], 0)); ny, nx = a.shape
        if not (-15 < x < nx + 15 and -15 < y < ny + 15): print(i, h.header.get('EXTNAME'), 'place at', round(x), round(y), 'of', nx, ny, 'outside'); continue
        t = hunt.ps1(p['ra'], p['dec']); X, Y = w.all_world2pix(t[:, 0], t[:, 1], 0); F = seeing(a, X, Y); fw = np.median(F[:, 0]) if len(F) else 5.; sg = fw / 2.355; dx, dy = (np.median(F[:, 1]), np.median(F[:, 2])) if len(F) > 2 else (0, 0)
        bad = ~np.isfinite(a) | (a <= 0); im = np.where(bad, 0, a - np.median(a[~bad])); sd = 1.4826 * np.median(abs(im[~bad])); im = np.where(bad, 0, im - uniform_filter(np.clip(im, -3 * sd, 3 * sd), 61)); W = gaussian_filter((~bad).astype(float), sg, mode='constant'); G = gaussian_filter(im, sg, mode='constant'); nz = 1.4826 * np.median(abs(G[W > .9])); sn = np.where(W > .8, G / nz, 0); x += dx; y += dy
        yy, xx = np.indices(sn.shape); r, d = w.all_pix2world(xx - dx, yy - dy, 0); E, N = (r - p['ra']) * np.cos(np.radians(p['dec'])) * 3600, (d - p['dec']) * 3600; c2 = iv[0, 0] * E * E + 2 * iv[0, 1] * E * N + iv[1, 1] * N * N; k = c2 < 5.99; pk = k & (sn == maximum_filter(sn, 5)) & (sn > 2.5)
        zp = h0.get('PHOT_C') or h.header.get('PHOT_C') or np.nan; m5 = zp + 2.5 * np.log10(h0['EXPTIME']) - 2.5 * np.log10(5 * nz * 4 * np.pi * sg ** 2) if np.isfinite(zp) else np.nan
        print(i, h.header.get('EXTNAME'), 'mid', round(mid, 5), 'place at', round(x), round(y), 'of', nx, ny, f'stars {len(F)} FWHM {fw * .186:.2f}" offset {dx * .186:.2f},{dy * .186:.2f}" depth5 (if PHOT_C per second) {m5:.2f}', 'at the place now %.1f; peaks inside:' % sn[int(round(y)), int(round(x))], [(round(E[b, a_], 2), round(N[b, a_], 2), round(sn[b, a_], 1)) for b, a_ in zip(*np.where(pk))], 'covered', round(float((W[k] > .8).mean()), 2) if k.any() else 0)
