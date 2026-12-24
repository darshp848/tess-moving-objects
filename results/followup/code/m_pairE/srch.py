"""Search one DECam exposure inside a predicted ellipse. Rule: results/followup/m_pairE_rules.txt."""
import os, io, json, sys, numpy as np, arch, im
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import maximum_filter, median_filter, gaussian_filter, zoom
from scipy.signal import fftconvolve
from concurrent.futures import ThreadPoolExecutor
P = 0.263; CUT = '/home/user/pairE_data/cut/'; os.makedirs(CUT, exist_ok=True); REL = dict(g=.6, r=0., i=-.2, z=-.3, Y=-.35, VR=.2)


class Cut:
    """Part of a CCD: background-free image a, noise sd (per pixel), WCS, star width, zero point, matched-filter S/N map."""
    def __init__(s, lay, cid, ra, dec, half, dq):
        f = f'{CUT}{lay}_{cid}_{ra:.3f}_{dec:.3f}_{half:.0f}.npz'
        if not os.path.exists(f):
            a, w, h, q = im.ccd(lay, cid, dq); x, y = map(float, w.all_world2pix(ra, dec, 0)); n = int(half / P); x0, x1 = max(0, int(x) - n), min(a.shape[1], int(x) + n); y0, y1 = max(0, int(y) - n), min(a.shape[0], int(y) + n)
            if x1 - x0 < 60 or y1 - y0 < 60: a = np.zeros((1, 1), 'f4'); x0 = y0 = 0; q = None
            else: a = a[y0:y1, x0:x1]; q = None if q is None else q[y0:y1, x0:x1]
            np.savez(f, a=a, q=np.zeros((1, 1), 'i2') if q is None else q.astype('i2'), hdr=h.tostring(), o=[x0, y0])
            for k in ('image', 'dq'):
                g = f'{im.D}{lay}_{cid}_{k}.fits'
                if os.path.exists(g): os.remove(g)
        Z = np.load(f); s.a = Z['a'].astype('f4'); s.q = Z['q'] if Z['q'].size > 1 else None; s.w = WCS(fits.Header.fromstring(str(Z['hdr']))); s.x0, s.y0 = Z['o']; s.ok = s.a.size > 1; s.cid, s.lay = cid, lay
        if not s.ok: return
        s.bad = ~np.isfinite(s.a) | (s.a == 0)
        if s.q is not None: s.bad |= np.isin(s.q, (1, 2, 3, 4, 8))
        s.prep()

    def prep(s):
        b = np.where(s.bad, np.nan, s.a); n = 64; ny, nx = max(1, b.shape[0] // n), max(1, b.shape[1] // n); m = np.empty((ny, nx)); v = m.copy()
        for i in range(ny):
            for j in range(nx):
                t = b[i * n:(i + 1) * n if i < ny - 1 else None, j * n:(j + 1) * n if j < nx - 1 else None]; t = t[np.isfinite(t)]
                if t.size < 200: m[i, j] = v[i, j] = np.nan; continue
                for _ in range(4): c = np.median(t); q = 1.4826 * np.median(abs(t - c)); t = t[abs(t - c) < 3 * q]
                m[i, j] = 2.5 * np.median(t) - 1.5 * t.mean(); v[i, j] = t.std()
        for z in (m, v): z[~np.isfinite(z)] = np.nanmedian(z)
        m = median_filter(m, 3, mode='nearest'); up = lambda z: zoom(z, (b.shape[0] / ny, b.shape[1] / nx), order=1, mode='nearest', grid_mode=True)[:b.shape[0], :b.shape[1]]
        s.bg, s.sd = up(m).astype('f4'), up(v).astype('f4'); s.d = np.where(s.bad, 0, s.a - s.bg)

    def pix(s, ra, dec): x, y = s.w.all_world2pix(ra, dec, 0); return x - s.x0, y - s.y0
    def sky(s, x, y): return s.w.all_pix2world(np.asarray(x) + s.x0, np.asarray(y) + s.y0, 0)

    def calib(s, cat, filt):
        """Star width, zero point and place offset from PSF-type stars of the DR10 catalog."""
        x, y = s.pix(cat['ra'], cat['dec']); mg = cat['mag_' + (filt if 'mag_' + filt in cat else 'r')]; ok = (cat['type'] == 'PSF') & (mg > 16.5) & (mg < 21.) & (x > 15) & (x < s.a.shape[1] - 16) & (y > 15) & (y < s.a.shape[0] - 16); R = []; I = np.where(ok)[0]; I = I[::max(1, len(I) // 250)]
        for i in I:
            r = s.gfit(x[i], y[i]); d = np.hypot((cat['ra'] - cat['ra'][i]) * np.cos(np.radians(cat['dec'][i])), cat['dec'] - cat['dec'][i]) * 3600
            if r and ((d < 6) & (cat['mag_any'] < mg[i] + 2.5)).sum() == 1: R.append((*r, mg[i], cat['ra'][i], cat['dec'][i], cat['pmra'][i], cat['pmdec'][i]))
        s.nstar = len(R); R = np.array(R)
        if len(R) < 4: s.fw, s.zp, s.off, s.offsd = (np.median(R[:, 3]) if len(R) else 4.5), np.nan, np.zeros(2), np.nan; s.filter(); return
        s.fw = float(np.median(R[:, 3])); s.fwsd = float(1.48 * np.median(abs(R[:, 3] - s.fw))); s.filter()
        F = np.array([s.flux(a, b) for a, b in R[:, :2]]); g = F > 0; z = R[g, 5] + 2.5 * np.log10(F[g]); s.zp = float(np.median(z)); s.zpsd = float(1.48 * np.median(abs(z - s.zp)))
        ra, de = s.sky(R[:, 0], R[:, 1]); o = np.c_[(ra - R[:, 6]) * np.cos(np.radians(de)), de - R[:, 7]] * 3600; s.off = np.median(o, 0); s.offsd = float(1.48 * np.median(abs(o - s.off)))

    def filter(s):
        k = int(np.ceil(s.fw * 1.5)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; sg = s.fw / 2.3548; s.K = np.exp(-(xx**2 + yy**2) / 2 / sg**2); s.K /= s.K.sum(); iv = np.where(s.bad, 0, 1 / s.sd**2)
        N = fftconvolve(s.d * iv, s.K, mode='same'); W = fftconvolve(iv, s.K**2, mode='same'); full = (s.K**2).sum() / s.sd**2; W = np.maximum(W, 0); s.cov = W / full; s.fl = np.where(s.cov > .5, N / np.maximum(W, 1e-30), 0); s.fe = np.where(s.cov > .5, 1 / np.sqrt(np.maximum(W, 1e-30)), np.inf)
        s.sn = np.where(s.cov > .5, s.fl / s.fe, np.nan); g = s.sn[np.isfinite(s.sn)]; g = g[abs(g) < 3]; s.snsc = float(max(1., 1.4826 * np.median(abs(g - np.median(g))))); s.sn = s.sn / s.snsc; s.fe = s.fe * s.snsc

    def flux(s, x, y):
        i, j = int(round(y)), int(round(x)); return s.fl[max(0, i - 1):i + 2, max(0, j - 1):j + 2].max()

    def at(s, ra, dec, rad=.6):
        """largest S/N within rad arcsec, flux error there; nan if not covered"""
        x, y = map(float, s.pix(ra, dec)); r = rad / P; i0, i1, j0, j1 = int(np.floor(y - r)), int(np.ceil(y + r)) + 1, int(np.floor(x - r)), int(np.ceil(x + r)) + 1
        if i0 < 0 or j0 < 0 or i1 > s.a.shape[0] or j1 > s.a.shape[1]: return np.nan, np.nan
        yy, xx = np.mgrid[i0:i1, j0:j1]; m = np.hypot(yy - y, xx - x) <= max(r, .75); v = s.sn[i0:i1, j0:j1][m]
        if not np.isfinite(v).all(): return np.nan, np.nan
        return float(v.max()), float(np.median(s.fe[i0:i1, j0:j1][m]))

    def gfit(s, x, y, k=9):
        """Gaussian fit (round, free width): x, y, flux, fwhm, peak"""
        from scipy.optimize import least_squares
        i, j = int(round(float(y))), int(round(float(x))); i0, j0 = i - k, j - k
        if i0 < 0 or j0 < 0 or i + k + 1 > s.a.shape[0] or j + k + 1 > s.a.shape[1]: return None
        d = s.d[i0:i + k + 1, j0:j + k + 1]; b = s.bad[i0:i + k + 1, j0:j + k + 1]; sd = s.sd[i, j]
        if b[k - 3:k + 4, k - 3:k + 4].any(): return None
        yy, xx = np.mgrid[0:2 * k + 1, 0:2 * k + 1]; f = lambda p: ((p[2] * np.exp(-((xx - p[0])**2 + (yy - p[1])**2) / 2 / p[3]**2) + p[4] - d) / sd)[~b]
        q = least_squares(f, [k + x - j, k + y - i, max(d[k - 1:k + 2, k - 1:k + 2].max(), sd), 1.9, 0], bounds=([0, 0, 0, .4, -np.inf], [2 * k, 2 * k, np.inf, 6, np.inf]))
        return q.x[0] + j0, q.x[1] + i0, q.x[2] * 2 * np.pi * q.x[3]**2, q.x[3] * 2.3548, q.x[2]

    def peaks(s, lim=5.):
        m = np.nan_to_num(s.sn, nan=-9); k = (m == maximum_filter(m, 7)) & (m >= lim); i, j = np.where(k); k = (i > 4) & (j > 4) & (i < s.a.shape[0] - 5) & (j < s.a.shape[1] - 5); return j[k], i[k]

    def mag(s, f): return s.zp - 2.5 * np.log10(max(f, 1e-9))


def catalog(ra, dec, half, lay='ls-dr10'):
    f = f'{CUT}cat_{lay}_{ra:.4f}_{dec:.4f}_{half:.0f}.fits'
    if not os.path.exists(f):
        c = np.cos(np.radians(dec)); h = half / 3600; b = arch.get(f'https://www.legacysurvey.org/viewer/{lay}/cat.fits', dict(ralo=f'{ra - h / c:.5f}', rahi=f'{ra + h / c:.5f}', declo=f'{dec - h:.5f}', dechi=f'{dec + h:.5f}'), timeout=180).content; open(f, 'wb').write(b)
    t = fits.open(f)[1].data; o = dict(ra=np.asarray(t['ra'], float), dec=np.asarray(t['dec'], float), type=np.array([str(v).strip() for v in t['type']]), pmra=np.asarray(t['pmra'], float) if 'pmra' in t.names else np.zeros(len(t)), pmdec=np.asarray(t['pmdec'], float) if 'pmdec' in t.names else np.zeros(len(t)))
    for b in 'griz':
        v = np.asarray(t['flux_' + b], float) if 'flux_' + b in t.names else np.zeros(len(t)); o['mag_' + b] = np.where(v > 0, 22.5 - 2.5 * np.log10(np.maximum(v, 1e-9)), 99.)
    o['mag_any'] = np.min([o['mag_' + b] for b in 'griz'], 0); return o


def points(ra, dec, half): c = np.cos(np.radians(dec)); return [(ra + i * half / 3600 / c, dec + j * half / 3600) for i in (-1, 0, 1) for j in (-1, 0, 1)]
