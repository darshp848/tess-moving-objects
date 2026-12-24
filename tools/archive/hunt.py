"""Transient search inside a predicted ellipse on single DECam CCDs (Legacy Surveys viewer).
hunt(exposure 'c4d_yymmdd_hhmmss', place, chi2max) -> peaks with S/N >= 5 in that image and < 3.5 at the same sky place in images of other nights."""
import sys, json, io, csv, os, pickle, numpy as np, ls1, eph
from concurrent.futures import ThreadPoolExecutor
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, median_filter, map_coordinates, uniform_filter
P = .27                                             # arcsec per DECam pixel
def ps1(ra, de, r=.3):
    """Pan-STARRS1 DR1 stars near a place (mean PSF magnitudes, DR2 from MAST), cached: ra, dec, g, r, i, z."""
    f = f'{ls1.SP}/ps1_{ra:.2f}_{de:+.2f}.npy'
    if os.path.exists(f): return np.load(f)
    t = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', dict(ra=f'{ra:.4f}', dec=f'{de:.4f}', radius=r, pagesize=50000, **{'nDetections.gte': 6, 'rMeanPSFMag.lt': 20.5, 'rMeanPSFMag.gt': 15.5, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,rMeanKronMag]'})).text
    a = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); a = a[abs(a[:, 3] - a[:, 6]) < .05][:, :6]; np.save(f, a); return a
class Im:
    """Cutout around a place: matched filter S/N map, zero point from PS1 stars, 5 sigma depth."""
    def __init__(s, key, ra, de, filt, half=420, layer='ls-dr10', zp=True):
        a, h = ls1.ccd(key, layer); q = ls1.ccd(key, layer, 'dq-data')[0] if 1 else 0; s.key, s.w, s.fwhm, s.filt = key, WCS(h), float(h.get('FWHM') or 5), filt; x, y = map(float, s.w.all_world2pix(ra, de, 0)); s.sig = s.fwhm / 2.355
        x0, y0 = max(0, int(x) - half), max(0, int(y) - half); s.x0, s.y0 = x0, y0; c = a[y0:int(y) + half + 1, x0:int(x) + half + 1]
        if min(c.shape + (999,)) < 40: raise ValueError('off chip')
        s.bad = ~np.isfinite(c) | (c == 0) | (q[y0:int(y) + half + 1, x0:int(x) + half + 1] > 0); c = np.where(s.bad, np.nan, c); s.med = np.nanmedian(c); s.im = np.where(s.bad, 0, c - s.med); sd0 = 1.4826 * np.median(abs(s.im[~s.bad]))
        bg = uniform_filter(np.clip(s.im, -3 * sd0, 3 * sd0), 81) / np.maximum(uniform_filter((~s.bad).astype(float), 81), .2); s.im = np.where(s.bad, 0, s.im - bg)
        g = lambda v: gaussian_filter(v, s.sig, mode='constant'); W = g((~s.bad).astype(float)); G = g(s.im); s.cov = W; k = W > .6; s.nz = 1.4826 * np.median(abs(G[k] - np.median(G[k]))); s.sn = np.where(k, G / s.nz, 0); s.G = G
        s.flux = 4 * np.pi * s.sig ** 2 * G; s.zp = np.nan
        if zp:
            A = np.clip(a, None, None); t = ps1(ra, de); m = t[:, {'g': 2, 'r': 3, 'i': 4, 'z': 5}[filt]]; X, Y = s.w.all_world2pix(t[:, 0], t[:, 1], 0); v = []
            for xx, yy, mm in zip(X, Y, m):
                if 40 < xx < a.shape[1] - 40 and 40 < yy < a.shape[0] - 40 and 16.5 < mm < 20:
                    i, j = int(round(xx)), int(round(yy)); b = a[j - 25:j + 26, i - 25:i + 26]; b = b - np.median(b); g_ = gaussian_filter(b, s.sig)[23:28, 23:28].max() * 4 * np.pi * s.sig ** 2
                    if g_ > 0: v.append(mm + 2.5 * np.log10(g_))
            s.nstar = len(v); s.zp = float(np.median(v)) if len(v) > 3 else np.nan
        s.m5 = s.zp - 2.5 * np.log10(5 * s.nz * 4 * np.pi * s.sig ** 2)
    def sky(s, x, y): return s.w.all_pix2world(np.asarray(x) + s.x0, np.asarray(y) + s.y0, 0)
    def at(s, ra, de, rad=.6):
        """Highest S/N within rad arcsec of a place; nan when not covered."""
        x, y = s.w.all_world2pix(ra, de, 0); x, y = float(x) - s.x0, float(y) - s.y0; r = rad / P; H, W = s.sn.shape
        if not (r < x < W - r - 1 and r < y < H - r - 1): return np.nan
        yy, xx = np.mgrid[int(y - r):int(y + r) + 2, int(x - r):int(x + r) + 2]; k = np.hypot(xx - x, yy - y) <= r; return float(np.nanmax(np.where(k & (s.cov[yy, xx] > .6), s.sn[yy, xx], np.nan))) if (k & (s.cov[yy, xx] > .6)).any() else np.nan
def shape(im, x, y):
    """Width of the source against the matched filter: ratio of fluxes with a filter half and twice as wide; both 1 for a star."""
    a = im.im; o = []
    for f in (.6, 1.6):
        g = gaussian_filter(a[max(0, y - 30):y + 31, max(0, x - 30):x + 31], im.sig * f, mode='constant'); yy, xx = min(y, 30), min(x, 30); o.append(float(g[yy, xx] * 2 * np.pi * im.sig ** 2 * (1 + f * f) / im.flux[y, x]))
    return o
def moment(im, x, y):
    """FWHM (pixels) from an adaptive Gaussian moment."""
    r = int(3 * im.sig) + 2; a = im.im[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]; yy, xx = np.indices(a.shape); cx, cy, s2 = min(x, r) * 1., min(y, r) * 1., im.sig ** 2
    for _ in range(60):
        w = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / 2 / s2) * a; t = w.sum()
        if t <= 0: return np.nan, x, y
        cx += 2 * ((xx - cx) * w).sum() / t * .7; cy += 2 * ((yy - cy) * w).sum() / t * .7; m = (((xx - cx) ** 2 + (yy - cy) ** 2) * w).sum() / t / 2; s2 = np.clip(1 / max(1 / m - 1 / s2, 1e-3), .3 * im.sig ** 2, 6 * im.sig ** 2) * .5 + s2 * .5
    return 2.355 * s2 ** .5, cx + max(0, x - r), cy + max(0, y - r)
def hunt(exp, pl, chi=5.99, floor=.3, layer='ls-dr10', half=None, verbose=1, nshift=50, off=None):
    ra, de = pl['ra'], pl['dec']; C = np.array(pl['cov']) + np.eye(2) * floor ** 2; iv = np.linalg.inv(C); R = np.sqrt(chi * np.linalg.eigvalsh(C).max()); half = half or int((R + 45) / P); L = ls1.listing(ra, de, layer)
    c_ = np.cos(np.radians(de))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):       # chips that the ellipse touches
        if R > 12: L += ls1.listing(ra + dx * R * .8 / 3600 / c_, de + dy * R * .8 / 3600, layer)
    L = sorted(set(l[:4] + l[6:] for l in L)); me = [l for l in L if l[1] == exp]
    if not me: print(exp, 'place not on a chip; listed:', len(L)); return None
    def load(l):
        try: return l, Im(l[0], ra, de, l[2], half, layer)
        except Exception as e: return l, str(e)[:80]
    with ThreadPoolExecutor(4) as ex: Z = list(ex.map(load, L))
    ims = {l[0]: (l, z) for l, z in Z if not isinstance(z, str)}
    if verbose: print('==', exp, me[0][2], me[0][3], 's place', round(ra, 5), round(de, 5), 'axes', np.round(np.sqrt(np.linalg.eigvalsh(C))[::-1], 1)); [print('   ', l[1], l[2], l[3], z if isinstance(z, str) else f'5 sigma {z.m5:.2f} ({z.nstar} stars) FWHM {z.fwhm * P:.2f}"') for l, z in Z]
    out = []
    for l in me:
        if l[0] not in ims: continue
        t = ims[l[0]][1]; pk = (t.sn == maximum_filter(t.sn, 7)) & (t.sn >= 5) & (t.cov > .8); yy, xx = np.where(pk); r_, d_ = t.sky(xx, yy)
        for x, y, r, d in zip(xx, yy, r_, d_):
            v = [(z.at(r, d), k[1], k[2], z.m5) for k, z in ims.values() if k[1][4:10] != exp[4:10]]; v = [q for q in v if np.isfinite(q[0])]; mag = t.zp - 2.5 * np.log10(max(t.flux[y, x], 1e-9)); e = np.array([(r - ra) * c_, d - de]) * 3600
            out.append(dict(exp=exp, key=l[0], ra=float(r), dec=float(d), sn=float(t.sn[y, x]), mag=float(mag), E=float(e[0]), N=float(e[1]), chi2=float(e @ iv @ e), others=max([q[0] for q in v], default=np.nan), n=len(v), v=[(q[1], q[2], round(q[0], 1)) for q in v], x=int(x), y=int(y), w=moment(t, x, y)[0] / t.fwhm))
    tr = [o for o in out if o['n'] >= 2 and o['others'] < 3.5]; inside = [o for o in tr if o['chi2'] < chi]; rng = np.random.default_rng(1); cnt = 0; m = 0
    while m < nshift:
        o = rng.uniform(-half * P * .9, half * P * .9, 2)
        if o @ iv @ o < 4 * chi and R < half * P * .4: continue
        m += 1; cnt += any(np.array([q['E'], q['N']]).__sub__(o) @ iv @ (np.array([q['E'], q['N']]) - o) < chi for q in tr)
    if verbose:
        print(f'   peaks {len(out)}, not on other nights {len(tr)}, inside the ellipse {len(inside)}; shifted places that pass {cnt}/{nshift}')
        for o in sorted(inside, key=lambda q: q['chi2']): print(f"   RA {o['ra']:.5f} Dec {o['dec']:.5f} E {o['E']:+.1f} N {o['N']:+.1f} chi2 {o['chi2']:.2f} S/N {o['sn']:.1f} mag {o['mag']:.2f} width {o['w']:.2f} others max {o['others']:.1f} of {o['n']}")
    return dict(exp=exp, all=out, trans=tr, inside=inside, ims=ims, shifted=cnt, pl=pl)
