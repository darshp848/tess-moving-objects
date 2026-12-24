"""ESO 2.2 m WFI, 2016-04-07, Rc, 3 x 30 s (raw files, open). Overscan and smooth sky only; WCS per chip fitted to Gaia DR3 from the chip layout."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import night, meas
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import gaussian_filter, maximum_filter, uniform_filter
from scipy.spatial import cKDTree
P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'; SC = .238
LIST = [('2016-04-07T04:10:27.348', 8, (1103, 1790)), ('2016-04-07T04:12:12.589', 1, None), ('2016-04-07T04:12:12.589', 2, None), ('2016-04-07T04:13:57.261', 2, (1796, 3575))]
def chip(fn, k):
    H = fits.open(P + 'wfi/' + fn + '.fits'); h0 = H[0].header; e = H[k]; h = e.header; a = e.data.astype(float); return a, h, h0
def solve(a, bad, ra, de, xy0, jd):
    """Finds stars, matches with Gaia by a shift vote around the guess xy0 of the place (ra, de), then fits a TAN WCS with a linear matrix."""
    s = np.median(a[~bad]); d = np.where(bad, 0, a - s); d = d - uniform_filter(np.clip(d, -100, 100), 81); f = gaussian_filter(d, 1.8); sd = 1.4826 * np.median(abs(f[~bad])); mx = (maximum_filter(f, 9) == f) & (f > 12 * sd); y, x = np.where(mx); o = np.argsort(-f[y, x])[:250]; x, y = x[o].astype(float), y[o].astype(float)
    G = meas.gaia(round(ra, 2), round(de, 2), .18); G = G[G[:, 4] < 19.5]; yr = (jd - 2457389.) / 365.25; gr = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])); gd = G[:, 1] + G[:, 3] * yr / 3.6e6; E, N = night.off(ra, de, gr, gd); best = (0,)
    for th in np.radians(np.arange(-1.5, 1.51, .1)):
        u = -(E * np.cos(th) - N * np.sin(th)) / SC; v = (E * np.sin(th) + N * np.cos(th)) / SC; dx = (x[:, None] - u[None]).ravel(); dy = (y[:, None] - v[None]).ravel(); k = (abs(dx - xy0[0]) < 700) & (abs(dy - xy0[1]) < 700); h, ex, ey = np.histogram2d(dx[k], dy[k], bins=[np.arange(-700, 701, 8) + xy0[0], np.arange(-700, 701, 8) + xy0[1]]); h2 = h[:-1, :-1] + h[1:, :-1] + h[:-1, 1:] + h[1:, 1:]; i, j = np.unravel_index(np.argmax(h2), h2.shape)
        if h2[i, j] > best[0]: best = (h2[i, j], th, ex[i + 1], ey[j + 1], np.sort(h2.ravel())[-6])
    n, th, cx, cy, n2 = best; M = np.array([[-np.cos(th), np.sin(th)], [np.sin(th), np.cos(th)]]) / SC; c = np.array([cx, cy]); X = np.c_[E, N]; t = cKDTree(np.c_[x, y])
    for tol in (12, 6, 4, 3, 2, 2):
        p = X @ M.T + c; dd, j = t.query(p); k = dd < tol; B = np.c_[X[k], np.ones(k.sum())]; q = np.linalg.lstsq(B, np.c_[x, y][j[k]], rcond=None)[0]; M, c = q[:2].T, q[2]
    r = np.c_[x, y][j[k]] - B @ q; iM = np.linalg.inv(M) / 3600; w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [ra, de]; w.wcs.crpix = c + 1; w.wcs.cd = iM; print('votes %d (next %d) angle %.1f matched %d rms %.2f %.2f px; place at' % (n, n2, np.degrees(th), k.sum(), *r.std(0)), np.round(c, 1)); return w, int(k.sum())
def load():
    I = []
    for fn, k, xy in LIST:
        a, h, h0 = chip(fn, k); ny, nx = a.shape; jd = Time(fn).jd + h0['EXPTIME'] / 172800; ra, de, C, dm = night.place(jd, '809'); os_ = np.median(np.r_['1', a[:, 4:40], a[:, -40:-4]], 1); a = a - gaussian_filter(os_, 20)[:, None]; bad = a > 45000; bad[:, :52] = True; bad[:, -52:] = True; bad[:12] = True; bad[-36:] = True; print(fn, k, h.get('EXTNAME'), h.get('ESO DET CHIP1 ID'), 'sky', round(float(np.median(a[~bad])), 1))
        if xy is None: xy = (2048 + 48, 836) if k == 1 else (2 + 48, 836)
        w, n = solve(a, bad, ra, de, xy, jd); x, y = map(float, w.all_world2pix(ra, de, 0)); print('   place', round(x, 1), round(y, 1))
        if not (40 < x < nx - 40 and 10 < y < ny - 40): print('   off the chip'); continue
        # columns: remove the median of each column after the smooth sky (bias pattern)
        x0, x1, y0, y1 = max(0, int(x) - 1400), min(nx, int(x) + 1400), max(0, int(y) - 1400), min(ny, int(y) + 1400); I.append(dict(a=a[y0:y1, x0:x1], bad=bad[y0:y1, x0:x1], w=w.deepcopy(), jd=jd, site='809', filt='r', name='WFI.' + fn + '[%d]' % k, fwhm=5., gmin=15.)); I[-1]['w'].wcs.crpix -= [x0, y0]
    return I
if __name__ == '__main__':
    I = load(); o, st, keep = night.run('2016-04-07 WFI', I, SC, half=60); json.dump(o, open(P + 'r_wfi.json', 'w'), default=float); pickle.dump((st, o), open(P + 'st_wfi.pkl', 'wb'))
