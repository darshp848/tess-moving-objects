"""Width of the DECam sources against stars of the same CCD: ratio of S/N in filters of 0.7, 1 and 1.5 times the star width, and centroid."""
import run, numpy as np, json
from zs import D0, f
from scipy.ndimage import gaussian_filter
import requests
st = {n: np.array([(float(r['raMean']), float(r['decMean']), float(r['rMeanPSFMag'] or -9)) for r in json.load(open(D0 / f'ps1_{n}.json')) if 18.5 < float(r['rMeanPSFMag'] or -9) < 21 and -.2 < float(r['rMeanPSFMag'] or 0) - float(r['rMeanKronMag'] or 9) < 0]) for n in ('181101', '190915', '191009')}
for n, c, ra, de, s in (('181101', 'decam-789669-N27', 74.091773, -3.547201, 1.07), ('181101', 'decam-789724-S9', 74.088011, -3.548275, .89), ('190915', 'decam-895378-N12', 77.205609, -.394423, 1.48), ('191009', 'decam-901934-N25', 77.029156, -.696341, 1.07)):
    a, w = f.ccd_image(c, 'ls-dr10', D0 / 'dec'); a = np.array(a, float); b = ~np.isfinite(a) | (a == 0); a = np.where(b, np.nanmedian(a[~b]), a); s /= 2.355 * .262
    def m(r, d):
        x, y = [float(v) for v in w.all_world2pix(r, d, 0)]; X, Y = int(round(x)), int(round(y))
        if not (30 < X < a.shape[1] - 31 and 30 < Y < a.shape[0] - 31) or b[Y - 9:Y + 10, X - 9:X + 10].any(): return None
        q = a[Y - 30:Y + 31, X - 30:X + 31]; q = q - np.median(q); G = [gaussian_filter(q, k * s) for k in (.7, 1, 1.5)]; v = [g[28:33, 28:33].max() for g in G]; return v[0] / v[1], v[2] / v[1]
    R = np.array([z for z in (m(r, d) for r, d, _ in st[n]) if z]); me = m(ra, de); print(n, c, 'stars', len(R), 'narrow/normal: stars', np.percentile(R[:, 0], [5, 50, 95]).round(2), 'source', round(me[0], 2), '| wide/normal: stars', np.percentile(R[:, 1], [5, 50, 95]).round(2), 'source', round(me[1], 2))
