"""Magnitudes of the file (and of its g images, which carry none) against Pan-STARRS stars (DR2 mean PSF magnitudes) on the same chip, small apertures. python mag5.py FILE.psv HDR_FOLDER OUT.json"""
import sys, json, csv, io, numpy as np, requests, sep, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
O = {}; h = None
for l in open(sys.argv[1]):
    c = l.rstrip('\n').split('|')
    if c[0] == 'permID': h = c; continue
    if l[0] in '#!' or not l.strip(): continue
    p = dict(zip(h, c)); n = p['obsSubID']
    if not n.startswith('decam'): continue
    x = fits.open(f'{sys.argv[2]}/{n}.fits'); d = x[-1].data.astype(np.float32).copy(order='C'); w = WCS(x[-1].header); b = str(x[0].header['FILTER']).strip()[0]; ny, nx = d.shape; bad = ~np.isfinite(d) | (d == 0); d[bad] = 0; g = sep.Background(d, mask=bad); d = d - g.back(); a0, d0 = w.all_pix2world(nx / 2, ny / 2, 0)
    r = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': float(a0), 'dec': float(d0), 'radius': .17, 'nDetections.gte': 5, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,iMeanKronMag]', 'pagesize': 20000}, headers={'User-Agent': 'astro-research-client/1.0'}, timeout=60)
    T = np.array([[float(v or -999) for v in q] for q in list(csv.reader(io.StringIO(r.text)))[1:]]); g_, r_, i_ = T[:, 2], T[:, 3], T[:, 4]; k = (g_ > 0) & (r_ > 0) & (i_ > 0) & (abs(i_ - T[:, 5]) < .1); T = T[k]; m = T[:, {'g': 2, 'r': 3, 'i': 4}[b]]; col = T[:, 2] - T[:, 3]; T = T[(m > 17.) & (m < 21.)]; col = T[:, 2] - T[:, 3]; m = T[:, {'g': 2, 'r': 3, 'i': 4}[b]]
    X = w.all_world2pix(T[:, :2], 0); ok = (X[:, 0] > 30) & (X[:, 0] < nx - 30) & (X[:, 1] > 30) & (X[:, 1] < ny - 30); X, col, m = X[ok], col[ok], m[ok]; far = np.array([np.sort(np.hypot(*(X - y).T))[1] for y in X]) > 15; pk = np.array([d[int(y[1]) - 2:int(y[1]) + 4, int(y[0]) - 2:int(y[0]) + 4].max() for y in X]); u = far & (pk < 25000); print(n, b, 'stars listed', len(T), 'on chip', len(X), 'used', int(u.sum())); X, col, m = X[u], col[u], m[u]; X[:, 0], X[:, 1], _ = sep.winpos(d, X[:, 0], X[:, 1], 2.); v = np.array([25 < a < nx - 25 and 25 < c < ny - 25 and not bad[int(c) - 20:int(c) + 21, int(a) - 20:int(a) + 21].any() for a, c in X]); X, col, m = X[v], col[v], m[v]
    t = w.all_world2pix([[float(p['ra']), float(p['dec'])]], 0)[0]; e = {}
    for rad in (3., 4.):
        f = sep.sum_circle(d, X[:, 0], X[:, 1], rad, mask=bad, bkgann=(12, 18))[0]; z = m + 2.5 * np.log10(np.maximum(f, 1)); q = np.isfinite(z) & (f > 100) & (abs(z - np.median(z)) < .5)
        for _ in range(5): A = np.c_[np.ones(q.sum()), col[q] - .5]; k = np.linalg.lstsq(A, z[q], rcond=None)[0]; s = z - k[0] - k[1] * (col - .5); q &= abs(s) < 3 * 1.4826 * np.median(abs(s[q]))
        F, E, _ = sep.sum_circle(d, [t[0]], [t[1]], rad, err=g.globalrms, mask=bad, bkgann=(12, 18)); e[f'aperture_{rad:.0f}px'] = dict(mag=round(float(k[0] - 2.5 * np.log10(F[0])), 2), err=round(float(1.0857 * E[0] / F[0]), 2), stars=int(q.sum()), colour_term=round(float(k[1]), 3), scatter=round(float(np.std(s[q])), 3))
    O[n] = dict(file=[p['mag'], p['rmsMag'], p['band']], for_g_minus_r=.5, **e); print(n, O[n])
json.dump(O, open(sys.argv[3], 'w'), indent=1)
