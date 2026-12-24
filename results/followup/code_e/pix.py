"""Pixels through the Legacy Surveys viewer: list exposures at a place, get one CCD, matched-filter S/N map.
pix.py look RA DEC IMAGE out.png : cutout, S/N at the place in this image and in all other-night images."""
import sys, re, os, gzip, warnings, numpy as np
sys.path.insert(0, '/root/work/fu13/b/tools/b'); import archives as A
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, maximum_filter; warnings.filterwarnings('ignore')
D = '/root/work/fu13/img/'
def lst(ra, de):
    """{exposure: (layer, ccd, band)} of the CCDs whose image holds the place. A layer that fails is reported, not hidden."""
    o = {}
    for y in ('ls-dr11', 'ls-dr10'):
        try: s = A.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=y)).text
        except Exception as e: print('   LIST FAILED', y, str(e)[-40:]); continue
        for c, b, i in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) .*?(c4d_\d{6}_\d{6})' % y, s): o.setdefault(i, (y, c, b))
    return o
def ccd(y, c, kind='image-data'):
    f = D + f'{y}_{c}.fits'
    if not os.path.exists(f):
        b = A.get(f'https://www.legacysurvey.org/viewer/image-data/{y}/{c}', timeout=120).content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        if b[:6] != b'SIMPLE': raise RuntimeError('no image: ' + repr(b[:60]))
        open(f, 'wb').write(b)
    h = fits.open(f, memmap=True)[-1]; return h.data, WCS(h.header), h.header
def cut(y, c, ra, de, half=60):
    a, w, hd = ccd(y, c); x, z = map(float, w.all_world2pix(ra, de, 0)); xi, zi = int(round(x)), int(round(z)); y0, x0 = max(0, zi - half), max(0, xi - half); s = np.array(a[y0:zi + half + 1, x0:xi + half + 1], float)
    if min(s.shape, default=0) < 20: return None
    return s, x - x0, z - y0, w, x0, y0, hd
def seeing(a, w0=None):
    """Median Gaussian sigma (px) of isolated stars from moments of bright unsaturated peaks."""
    b = np.array(a[::1, ::1][200:1200, 200:1200], float); b -= np.nanmedian(b); G = gaussian_filter(np.nan_to_num(b), 1.5); sd = 1.48 * np.median(abs(G)); pk = np.argwhere((G == maximum_filter(G, 25)) & (G > 40 * sd) & (G < 600 * sd)); s = []
    yy, xx = np.indices((15, 15)) - 7
    for y, x in pk[:400]:
        if 8 < y < b.shape[0] - 8 and 8 < x < b.shape[1] - 8:
            q = b[y - 7:y + 8, x - 7:x + 8]; s.append(gsig(q))
    return float(np.nanmedian(s)) if s else 2.
def gsig(q):
    from scipy.optimize import least_squares
    n = q.shape[0] // 2; yy, xx = np.indices(q.shape) - n; f = lambda p: (p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / p[3]**2) + p[4] - q).ravel(); r = least_squares(f, [q[n, n], 0, 0, 1.8, 0], max_nfev=40); return abs(r.x[3])
def fit(q, x, y, sig, free=False):
    """Gaussian fit at (x, y): position, flux, S/N, sigma."""
    from scipy.optimize import least_squares
    xi, yi = int(round(x)), int(round(y)); n = 7; b = q[yi - n:yi + n + 1, xi - n:xi + n + 1]; yy, xx = np.indices(b.shape); yy = yy + yi - n; xx = xx + xi - n; no = 1.48 * np.nanmedian(abs(q - np.nanmedian(q)))
    f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / (p[4] if free else sig)**2) + p[3] - b) / no).ravel(); p0 = [np.nanmax(b) - np.nanmedian(b), x, y, np.nanmedian(b)] + ([sig] if free else []); r = least_squares(f, p0); C = np.linalg.inv(r.jac.T @ r.jac); return r.x, np.sqrt(np.diag(C)), 2 * r.cost / b.size
def snmap(s, sig=1.7):
    bad = ~np.isfinite(s) | (s == 0); s = np.where(bad, 0, s - np.median(s[~bad])); G = gaussian_filter(s, sig); sd = 1.48 * np.median(abs(G[~bad] - np.median(G[~bad]))); return G / sd, bad
def look(ra, de, im, png=None, rad=.6):
    L = lst(ra, de); t = A.decam_sec(im); R = []; keep = []
    for i, (y, c, b) in sorted(L.items()):
        z = A.decam_sec(i); me = z[0] == t[0] and abs(z[1] - t[1]) < 5
        try: q = cut(y, c, ra, de)
        except Exception as e: print('   ', i, b, 'error', str(e)[:80]); continue
        if q is None: continue
        s, x, yy, w, *_ = q; G, bad = snmap(s); iy, ix = np.indices(s.shape); d = np.hypot(ix - x, iy - yy) * .262; v = G[d < rad].max() if (d < rad).any() else np.nan; o = bad[d < rad].mean() if (d < rad).any() else 1
        R.append((i, b, me, v, o)); keep.append((i, b, me, s, x, yy, w)); print('   ', i, b, '<== THIS' if me else '', 'S/N within %.1f" %.1f' % (rad, v), 'masked %.2f' % o, y, c, flush=True)
    if png:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        n = len(keep); f, ax = plt.subplots(1, n, figsize=(2.2 * n, 2.6), squeeze=False)
        for a, (i, b, me, s, x, yy, w) in zip(ax[0], keep):
            m = np.nanmedian(s); d = 1.48 * np.nanmedian(abs(s - m)); a.imshow(gaussian_filter(np.nan_to_num(s), .8), vmin=m - 2 * d, vmax=m + 5 * d, cmap='gray', origin='lower'); a.plot(x, yy, 'o', mfc='none', mec='r' if me else 'c', ms=16); a.set_title(i[4:] + ' ' + b, fontsize=7, color='r' if me else 'k'); a.set_xticks([]); a.set_yticks([]); a.set_xlim(x - 40, x + 40); a.set_ylim(yy - 40, yy + 40)
        f.tight_layout(); f.savefig(png, dpi=80)
    return R
if __name__ == '__main__': look(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
