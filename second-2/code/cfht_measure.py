#!/usr/bin/env python3
"""Blind measurement of the CFHT MegaCam places of session second-2.
Own star-shape fit and own tie to Gaia DR3. Made by an AI program; not checked by an astronomer.
Usage: python3 -I cfht_measure.py <data dir> <out json>
"""
import sys, os, json, csv, warnings
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy import ndimage, signal, optimize

warnings.simplefilter('ignore')
BASE = sys.argv[1]
OUT = sys.argv[2]
RNG = np.random.default_rng(20261225)
FIELD = sys.argv[3]
R = int(sys.argv[4])  # half size of star-shape stamp, pixels (12 for round stars, 22 for the trailed field)

PLACES = [
    ('M09', '789146p', 134.86824, -3.8198, 'A', 'i'),
    ('M14', '789146p', 134.8714, -3.81424, 'A', 'i'),
    ('M15', '789147p', 134.86638, -3.8241, 'A', 'i'),
    ('M33', '789147p', 134.86821, -3.81941, 'A', 'i'),
    ('M12', '1534609p', 166.23663, -0.58139, 'B', 'r'),
    ('M21', '1534610p', 166.23221, -0.57857, 'B', 'r'),
    ('M30', '1534610p', 166.23623, -0.58157, 'B', 'r'),
]
PLACES = [q for q in PLACES if q[4] == FIELD]
OTHER = {'A': ['986924p', '987069p', '831436p', '963360p'],
         'B': ['1608495p', '1608496p', '1608639p', '1608640p']}


def readcsv(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def fl(v):
    try:
        return float(v)
    except Exception:
        return np.nan


def gaia_at(field, mjd):
    rows = readcsv(os.path.join(BASE, 'cat', 'gaia_%s.csv' % field))
    yr = 2000.0 + (mjd - 51544.5) / 365.25
    out = []
    for r in rows:
        ra, de, pa, pd, g = fl(r['ra']), fl(r['dec']), fl(r['pmra']), fl(r['pmdec']), fl(r['phot_g_mean_mag'])
        haspm = np.isfinite(pa)
        if haspm:
            dt = yr - fl(r['ref_epoch'])
            de2 = de + pd * dt / 3.6e6
            ra2 = ra + pa * dt / 3.6e6 / np.cos(np.radians(de))
        else:
            ra2, de2 = ra, de
        out.append((ra2, de2, g, haspm))
    return np.array(out, float)


def background(d, box=64):
    ny, nx = d.shape
    gy = max(2, ny // box); gx = max(2, nx // box)
    med = np.zeros((gy, gx)); sig = np.zeros((gy, gx))
    ys = np.linspace(0, ny, gy + 1).astype(int); xs = np.linspace(0, nx, gx + 1).astype(int)
    for i in range(gy):
        for j in range(gx):
            b = d[ys[i]:ys[i + 1], xs[j]:xs[j + 1]]
            b = b[np.isfinite(b) & (b != 0)]
            if b.size < 50:
                med[i, j] = np.nan; sig[i, j] = np.nan; continue
            m = np.median(b); s = 1.4826 * np.median(np.abs(b - m))
            b2 = b[np.abs(b - m) < 3 * s]
            m = np.median(b2); s = 1.4826 * np.median(np.abs(b2 - m))
            med[i, j] = m; sig[i, j] = s
    for a in (med, sig):
        a[~np.isfinite(a)] = np.nanmedian(a)
    med = ndimage.median_filter(med, 3, mode='nearest'); sig = ndimage.median_filter(sig, 3, mode='nearest')
    zy = ny / gy; zx = nx / gx
    bm = ndimage.zoom(med, (zy, zx), order=1, mode='nearest', grid_mode=True)[:ny, :nx]
    sm = ndimage.zoom(sig, (zy, zx), order=1, mode='nearest', grid_mode=True)[:ny, :nx]
    return bm, sm


def centroid(d, x, y, r=5, it=6):
    for _ in range(it):
        ix, iy = int(round(x)), int(round(y))
        if ix - r < 0 or iy - r < 0 or ix + r + 1 > d.shape[1] or iy + r + 1 > d.shape[0]:
            return None
        s = d[iy - r:iy + r + 1, ix - r:ix + r + 1].copy()
        s -= np.median(np.concatenate([s[0], s[-1], s[:, 0], s[:, -1]]))
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        w = np.clip(s, 0, None) * ((xx - (x - ix)) ** 2 + (yy - (y - iy)) ** 2 <= r * r)
        if w.sum() <= 0:
            return None
        x, y = ix + (w * xx).sum() / w.sum(), iy + (w * yy).sum() / w.sum()
    return x, y


def stamp(d, ix, iy, r=R):
    if ix - r < 0 or iy - r < 0 or ix + r + 1 > d.shape[1] or iy + r + 1 > d.shape[0]:
        return None
    return d[iy - r:iy + r + 1, ix - r:ix + r + 1]


def fit_shape(d, psf, x0, y0, free=True, scale=1.0, sig=None):
    """Fit flux*shape + constant. Returns dict. Position free within +-2 px of start."""
    ix, iy = int(round(x0)), int(round(y0))
    s = stamp(d, ix, iy)
    if s is None:
        return None
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]

    def model(dx, dy):
        if scale != 1.0:
            p = ndimage.map_coordinates(psf, [(yy - dy) / scale + R, (xx - dx) / scale + R], order=3, mode='constant') / scale ** 2
        else:
            p = ndimage.shift(psf, (dy, dx), order=3, mode='constant')
        return p

    keep = [s != 0.0]  # masked pixels were set to exactly 0 and are left out of the fit
    base_keep = keep[0].copy()

    def solve(dx, dy):
        p = model(dx, dy)
        k = keep[0]
        pm = p[k] - p[k].mean(); sm = s[k] - s[k].mean()
        f = (pm * sm).sum() / (pm * pm).sum()
        res = np.zeros(s.shape); res[k] = sm - f * pm
        return f, res, pm, p

    def cost(v):
        if abs(v[0]) > 2.5 or abs(v[1]) > 2.5:
            return 1e30
        return (solve(v[0], v[1])[1] ** 2).sum()
    dx, dy = x0 - ix, y0 - iy
    for it in range(2):
        if free:
            o = optimize.minimize(cost, [x0 - ix, y0 - iy], method='Nelder-Mead', options=dict(xatol=0.01, fatol=1e-6, maxiter=200))
            dx, dy = o.x
        f, res, pm, p = solve(dx, dy)
        foot = ndimage.binary_dilation(p > 0.1 * p.max(), iterations=1)
        if it == 0:
            # pixels far above the model outside the footprint of the shape (cosmic rays, neighbours) are left out
            sc0 = 1.4826 * np.median(np.abs(res - np.median(res)))
            hot = (res > 5 * max(sc0, 1e-9)) & ~foot
            if not hot.any():
                break
            keep[0] = base_keep & ~(ndimage.binary_dilation(hot, iterations=2) & ~foot)
    k = keep[0]
    rk = res[k]
    scat = 1.4826 * np.median(np.abs(rk - np.median(rk)))
    scat_rms = rk.std()
    err = scat_rms / np.sqrt((pm * pm).sum())
    return dict(x=ix + dx, y=iy + dy, flux=f, err=err, snr=f / err, chi2=(rk ** 2).sum(), scat=scat_rms,
                maxres=float((res[foot & k] / max(scat, 1e-9)).max()), bg=float(s[k].mean() - f * p[k].mean()), n_left_out=int((~k).sum()))


def shape_numbers(psf):
    p = np.clip(psf, 0, None)
    up = ndimage.zoom(psf, 8, order=3)
    fwhm = 2 * np.sqrt((up > up.max() / 2).sum() / np.pi) / 8.0
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    m = (xx ** 2 + yy ** 2 <= (R - 2) ** 2)
    w = p * m; t = w.sum()
    cx, cy = (w * xx).sum() / t, (w * yy).sum() / t
    mxx = (w * (xx - cx) ** 2).sum() / t; myy = (w * (yy - cy) ** 2).sum() / t; mxy = (w * (xx - cx) * (yy - cy)).sum() / t
    ev, evec = np.linalg.eigh(np.array([[mxx, mxy], [mxy, myy]]))
    ang = np.degrees(np.arctan2(evec[1, 1], evec[0, 1])) % 180
    return fwhm, float(np.sqrt(ev[1] / ev[0])), float(ang), float(np.sqrt(max(12 * (ev[1] - ev[0]), 0)))


def polyterms(x, y, order):
    t = [np.ones_like(x)]
    for o in range(1, order + 1):
        for i in range(o + 1):
            t.append(x ** (o - i) * y ** i)
    return np.array(t).T


class Image:
    pass


def load_hdu(path, ra, dec):
    h = fits.open(path)
    best = None
    for x in h:
        if x.data is None or x.data.ndim != 2:
            continue
        w = WCS(x.header)
        px, py = w.all_world2pix(ra, dec, 0)
        ny, nx = x.data.shape
        m = min(px, py, nx - 1 - px, ny - 1 - py)
        if best is None or m > best[0]:
            best = (m, x, w)
    return best[1], best[2]


def process(path, ra, dec, field, band, name):
    im = Image(); im.name = name
    hdu, w = load_hdu(path, ra, dec)
    hd = hdu.header; im.hd = hd; im.w = w
    d = hdu.data.astype(float); im.raw = d
    im.bad = ~np.isfinite(d) | (d == 0)
    d = np.where(im.bad, np.nan, d)
    bm, sm = background(np.nan_to_num(d, nan=0.0))
    im.d = np.nan_to_num(d - bm, nan=0.0); im.sig = sm
    im.mjd0 = float(hd['MJD-OBS']); im.exptime = float(hd['EXPTIME'])
    im.mjdmid = im.mjd0 + im.exptime / 2 / 86400.0
    im.sat = float(hd.get('SATURATE', 60000))
    ny, nx = d.shape
    # Gaia stars
    g = gaia_at(field, im.mjdmid)
    gx, gy = w.all_world2pix(g[:, 0], g[:, 1], 0)
    # first pass: find bulk offset of the header solution with bright stars
    offs = []
    cand = []
    for i in range(len(g)):
        if not (R + 12 < gx[i] < nx - R - 12 and R + 12 < gy[i] < ny - R - 12):
            continue
        cand.append(i)
    # bulk offset of the header solution: histogram of (bright peak - Gaia) differences
    sb = ndimage.gaussian_filter(im.d, 1.5)
    mx = ndimage.maximum_filter(sb, max(15, 2 * R - 9))
    pk = np.where((sb == mx) & (sb > 12 * sm / 3.0) & ~im.bad)
    order_ = np.argsort(-sb[pk])[:600]
    pkx, pky = pk[1][order_].astype(float), pk[0][order_].astype(float)
    gi = [i for i in range(len(g)) if -200 < gx[i] < nx + 200 and -200 < gy[i] < ny + 200 and g[i, 2] < 20.5]
    dxs = (pkx[:, None] - gx[gi][None, :]).ravel(); dys = (pky[:, None] - gy[gi][None, :]).ravel()
    lim = 250
    H, xe, ye = np.histogram2d(dxs, dys, bins=[np.arange(-lim, lim + 1, 3.0)] * 2)
    H = ndimage.uniform_filter(H, 3) * 9
    j = np.unravel_index(np.argmax(H), H.shape)
    ox0, oy0 = xe[j[0]] + 1.5, ye[j[1]] + 1.5
    m = (np.abs(dxs - ox0) < 5) & (np.abs(dys - oy0) < 5)
    ox, oy = (np.median(dxs[m]), np.median(dys[m])) if m.sum() >= 3 else (0.0, 0.0)
    im.bulk_n = int(m.sum())
    im.bulk = (float(ox), float(oy))
    stars = []
    for i in cand:
        dd_ = np.hypot(pkx - gx[i] - ox, pky - gy[i] - oy)
        if len(dd_) == 0 or dd_.min() > max(12, 1.6 * R):
            continue
        k_ = int(np.argmin(dd_))
        c = centroid(im.d, pkx[k_], pky[k_], r=max(7, R - 4))
        if c is None:
            continue
        if np.hypot(c[0] - pkx[k_], c[1] - pky[k_]) > max(5, R / 2):
            continue
        ix, iy = int(round(c[0])), int(round(c[1]))
        s = stamp(im.d, ix, iy); sr = stamp(im.raw, ix, iy); sbad = stamp(im.bad, ix, iy)
        if s is None:
            continue
        peak = np.nanmax(sr)
        stars.append(dict(nbad=int(sbad.sum()), i=i, x=c[0], y=c[1], peak=peak, g=g[i, 2], pm=bool(g[i, 3]), tot=s.sum(), sn=s[R - 3:R + 4, R - 3:R + 4].sum() / (7 * sm[iy, ix])))
    # star shape: bright unsaturated isolated stars
    good = [s for s in stars if s['peak'] < 0.6 * im.sat and s['sn'] > 60 and s['nbad'] == 0]
    if len(good) < 8:
        good = [s for s in stars if s['peak'] < 0.8 * im.sat and s['sn'] > 20 and s['nbad'] == 0]
    print(name, 'gaia in frame', len(cand), 'centroided', len(stars), 'shape stars', len(good), [round(s['sn']) for s in stars][:30], flush=True)
    good.sort(key=lambda s: -s['sn'])
    st = []
    for s in good[:40]:
        ix, iy = int(round(s['x'])), int(round(s['y']))
        a = stamp(im.d, ix, iy).copy()
        a = ndimage.shift(a, (iy - s['y'], ix - s['x']), order=3, mode='nearest')
        edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        a -= np.median(edge)
        st.append(a / a.sum())
    im.npsf = len(st)
    if len(st) < 3:
        im.psf = None
        return im
    st = np.array(st)
    # drop stamps with neighbours: compare with first median
    med = np.median(st, axis=0)
    dev = np.array([np.abs(a - med).sum() for a in st])
    keep = dev <= np.median(dev) * 2.0
    psf = np.median(st[keep], axis=0)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    psf[xx ** 2 + yy ** 2 > R * R] = 0
    psf = np.where(psf < 0, 0, psf) if False else psf
    psf /= psf.sum()
    im.psf = psf; im.npsf = int(keep.sum())
    im.fwhm_px, im.elong, im.angle, im.trail_px = shape_numbers(psf)
    # pixel scale
    sc = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600.0
    im.scale = sc
    # refit all stars with the shape
    tie = []
    for s in stars:
        if s['peak'] > 0.85 * im.sat or not s['pm'] or s['sn'] < 8:
            continue
        if s['nbad'] > 0:
            # allowed only if no masked pixel lies on the footprint of the star shape
            footp = ndimage.binary_dilation(psf > 0.1 * psf.max(), iterations=2)
            if (stamp(im.bad, int(round(s['x'])), int(round(s['y']))) & footp).sum() > 0.2 * footp.sum():
                continue
            im.tie_masked = getattr(im, 'tie_masked', 0) + 1
        f = fit_shape(im.d, psf, s['x'], s['y'])
        if f is None or f['snr'] < 10:
            continue
        tie.append((gx[s['i']], gy[s['i']], f['x'], f['y'], f['snr'], s['g']))
    tie = np.array(tie)
    im.tie_n = len(tie)
    im.tie_order = 0; im.coef = None; im.tie_rms = np.nan; im.tie_loo = {}
    if len(tie) >= 3:
        xh, yh = tie[:, 0], tie[:, 1]
        dxm, dym = tie[:, 2] - xh, tie[:, 3] - yh
        xn, yn = (xh - nx / 2) / 1000.0, (yh - ny / 2) / 1000.0
        ok = np.ones(len(tie), bool)
        # clip gross outliers on order 0
        for _ in range(3):
            mx, my = np.median(dxm[ok]), np.median(dym[ok])
            rr = np.hypot(dxm - mx, dym - my)
            s0 = max(1.4826 * np.median(rr[ok]), 0.05)
            ok = rr < max(4 * s0, 0.5)
        best = None
        for order in (0, 1, 2, 3):
            A = polyterms(xn[ok], yn[ok], order)
            n = ok.sum()
            if n < A.shape[1] + 2:
                break
            loo = []
            for k in range(n):
                m = np.ones(n, bool); m[k] = False
                cx = np.linalg.lstsq(A[m], dxm[ok][m], rcond=None)[0]; cy = np.linalg.lstsq(A[m], dym[ok][m], rcond=None)[0]
                loo.append((A[k] @ cx - dxm[ok][k], A[k] @ cy - dym[ok][k]))
            loo = np.array(loo)
            l = float(np.sqrt((loo ** 2).mean()) * sc)  # per axis rms arcsec
            im.tie_loo[order] = round(l, 4)
            if best is None or l < 0.9 * best[0]:
                cx = np.linalg.lstsq(A, dxm[ok], rcond=None)[0]; cy = np.linalg.lstsq(A, dym[ok], rcond=None)[0]
                res = np.array([A @ cx - dxm[ok], A @ cy - dym[ok]])
                best = (l, order, cx, cy, float(np.sqrt((res ** 2).mean()) * sc), int(n), A.shape[1])
        if best:
            im.tie_order = best[1]; im.coef = (best[2], best[3]); im.tie_rms = best[4]; im.tie_nused = best[5]
            im.tie_looval = best[0]; im.tie_err = best[0] * np.sqrt(best[6] / best[5])
    # matched filter S/N map
    pm = psf - psf.mean()
    norm = (pm * pm).sum()
    med5 = ndimage.median_filter(im.d, 5)
    sharp = im.d - med5
    cr = (sharp > 8 * im.sig) & (sharp > 0.6 * np.abs(im.d))
    cr = ndimage.binary_dilation(cr, iterations=1)
    im.ncr = int(cr.sum())
    im.dclean = np.where(cr, med5, im.d)
    im.fluxmap = signal.fftconvolve(im.dclean, pm[::-1, ::-1], mode='same') / norm
    im.errmap = im.sig / np.sqrt(norm)
    im.snrmap = im.fluxmap / im.errmap
    # empirical scale of the noise: robust scatter of the S/N map itself
    v = im.snrmap[~ndimage.binary_dilation(im.bad, iterations=R)][::7]
    im.noise_scale = float(1.4826 * np.median(np.abs(v - np.median(v))))
    im.errmap = im.errmap * im.noise_scale; im.snrmap = im.snrmap / im.noise_scale
    im.badnear = ndimage.binary_dilation(im.bad, iterations=int(np.ceil(im.fwhm_px)))
    # zero point from Pan-STARRS mean PSF magnitudes
    ps = readcsv(os.path.join(BASE, 'cat', 'ps1mean_%s.csv' % field))
    key = band + 'MeanPSFMag'; kk = band + 'MeanKronMag'
    zs = []
    for r in ps:
        m = fl(r[key]); k = fl(r[kk])
        if not (15.5 < m < 21.0) or k < 0 or abs(m - k) > 0.15:
            continue
        x, y = im.sky2pix(fl(r['raMean']), fl(r['decMean']))
        if not (R + 3 < x < nx - R - 3 and R + 3 < y < ny - R - 3):
            continue
        sr = stamp(im.raw, int(round(x)), int(round(y)))
        if np.nanmax(sr) > 0.7 * im.sat or stamp(im.bad, int(round(x)), int(round(y))).any():
            continue
        f = fit_shape(im.d, psf, x, y)
        if f is None or f['snr'] < 20 or np.hypot(f['x'] - x, f['y'] - y) > max(2, R / 5):
            continue
        zs.append(m + 2.5 * np.log10(f['flux']))
    zs = np.array(zs)
    im.zp_n = len(zs)
    if len(zs) >= 3:
        im.zp = float(np.median(zs)); im.zp_err = float(1.4826 * np.median(np.abs(zs - im.zp)) / np.sqrt(len(zs)))
        im.zp_scat = float(1.4826 * np.median(np.abs(zs - im.zp)))
        im.zp_src = 'Pan-STARRS DR2 mean PSF %s, %d stars' % (band, len(zs))
    else:
        im.zp = float(hd.get('PHOT_C', np.nan)) + 2.5 * np.log10(im.exptime); im.zp_err = 0.2; im.zp_scat = np.nan
        im.zp_src = 'header PHOT_C plus 2.5 log exptime (too few Pan-STARRS stars)'
    return im


def sky2pix(self, ra, dec):
    x, y = self.w.all_world2pix(ra, dec, 0)
    x = np.asarray(x, float); y = np.asarray(y, float)
    if self.coef is not None:
        ny, nx = self.d.shape
        A = polyterms(np.atleast_1d((x - nx / 2) / 1000.0), np.atleast_1d((y - ny / 2) / 1000.0), self.tie_order)
        x = x + (A @ self.coef[0]).reshape(x.shape); y = y + (A @ self.coef[1]).reshape(y.shape)
    if x.ndim == 0:
        return float(x), float(y)
    return x, y


def pix2sky(self, x, y):
    xh, yh = x, y
    ny, nx = self.d.shape
    for _ in range(4):
        if self.coef is None:
            break
        A = polyterms(np.atleast_1d((xh - nx / 2) / 1000.0), np.atleast_1d((yh - ny / 2) / 1000.0), self.tie_order)
        xh = x - float(np.ravel(A @ self.coef[0])[0]); yh = y - float(np.ravel(A @ self.coef[1])[0])
    ra, dec = self.w.all_pix2world(xh, yh, 0)
    return float(ra), float(dec)


Image.sky2pix = sky2pix
Image.pix2sky = pix2sky


def peaks_near(im, x, y, rad_px, thr):
    ny, nx = im.d.shape
    ix, iy = int(round(x)), int(round(y)); r = int(np.ceil(rad_px)) + 1
    out = []
    mf = ndimage.maximum_filter(im.snrmap[max(iy - r - 3, 0):iy + r + 4, max(ix - r - 3, 0):ix + r + 4], 5)
    y0, x0 = max(iy - r - 3, 0), max(ix - r - 3, 0)
    sub = im.snrmap[y0:iy + r + 4, x0:ix + r + 4]
    for (j, i) in zip(*np.where((sub == mf) & (sub >= thr))):
        px, py = x0 + i, y0 + j
        if np.hypot(px - x, py - y) <= rad_px + 0.5:
            out.append((float(sub[j, i]), px, py))
    out.sort(reverse=True)
    return out


def maxsnr(im, x, y, rad_px):
    ny, nx = im.d.shape
    ix, iy = int(round(x)), int(round(y)); r = int(np.ceil(rad_px))
    if ix < 0 or iy < 0 or ix >= nx or iy >= ny:
        return None
    y0, y1, x0, x1 = max(iy - r, 0), min(iy + r + 1, ny), max(ix - r, 0), min(ix + r + 1, nx)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = (xx - x) ** 2 + (yy - y) ** 2 <= rad_px ** 2
    sub = im.snrmap[y0:y1, x0:x1]
    return float(sub[m].max())


def eval_peak(im, px, py):
    """Fit the star shape at a map peak; width ratio; pixel checks of rules 2 and 5."""
    ny, nx = im.d.shape
    f = fit_shape(im.d, im.psf, px, py)
    if f is None:
        return None, None, ['rule 5: within 12 px of cutout edge']
    best = None
    for sc_ in np.arange(0.5, 2.51, 0.1):
        ff = fit_shape(im.d, im.psf, f['x'], f['y'], free=False, scale=sc_)
        if best is None or ff['chi2'] < best[1]:
            best = (sc_, ff['chi2'])
    ix, iy = int(round(f['x'])), int(round(f['y']))
    sf = []
    if not (0.7 <= round(best[0], 2) <= 1.4):
        sf.append('rule 2: width ratio %.1f' % best[0])
    if min(ix, iy, nx - 1 - ix, ny - 1 - iy) < 10:
        sf.append('rule 5: within 10 px of edge')
    if im.badnear[iy, ix]:
        sf.append('rule 5: masked pixel within 1 FWHM')
    if f['maxres'] > 5:
        sf.append('rule 5: one pixel %.1f sigma above the fitted shape' % f['maxres'])
    if f['maxres'] > 5:
        # refit with the high pixels and their neighbours left out
        s_ = stamp(im.d, ix, iy)
        p_ = ndimage.shift(im.psf, (f['y'] - iy, f['x'] - ix), order=3, mode='constant')
        res = s_ - f['bg'] - f['flux'] * p_
        sc0 = 1.4826 * np.median(np.abs(res - np.median(res)))
        mk = ~ndimage.binary_dilation(res > 5 * sc0, iterations=1)
        pm = p_[mk] - p_[mk].mean(); sm_ = s_[mk] - s_[mk].mean()
        f2 = (pm * sm_).sum() / (pm * pm).sum(); r2 = sm_ - f2 * pm
        f['snr_without_high_pixels'] = float(f2 / (r2.std() / np.sqrt((pm * pm).sum()))); f['flux_without_high_pixels'] = float(f2)
        f['n_high_pixels'] = int((res > 5 * sc0).sum())
    return f, float(best[0]), sf


def best_valid(im, x, y, rad_px):
    """Highest map S/N within the radius of a peak that passes rules 2 and 5."""
    for (sn0, px, py) in peaks_near(im, x, y, rad_px, 3.5):
        f, wdt, sf = eval_peak(im, px, py)
        if f is not None and not sf:
            return sn0
    return 0.0


def blank_test(im, field, rad_px, n=300):
    ny, nx = im.d.shape
    ps = readcsv(os.path.join(BASE, 'cat', 'ps1mean_%s.csv' % field))
    cx, cy = im.sky2pix(np.array([fl(r['raMean']) for r in ps]), np.array([fl(r['decMean']) for r in ps]))
    vals_all = []; vals_clean = []
    tries = 0
    while len(vals_all) < n and tries < 20000:
        tries += 1
        x = RNG.uniform(40, nx - 40); y = RNG.uniform(40, ny - 40)
        ix, iy = int(x), int(y)
        if im.bad[iy - 20:iy + 21, ix - 20:ix + 21].any():
            continue
        v = maxsnr(im, x, y, rad_px)
        if v is None:
            continue
        vals_all.append(v)
        if np.min(np.hypot(cx - x, cy - y)) > rad_px + 2 * im.fwhm_px:
            vals_clean.append(best_valid(im, x, y, rad_px))
    return np.array(vals_all), np.array(vals_clean)


def ls_check(field, ra, dec):
    p = os.path.join(BASE, 'other', 'ls_%s.fits' % field)
    out = []
    try:
        h = fits.open(p)[0]; w = WCS(h.header).celestial
        x, y = w.all_world2pix(ra, dec, 0); x = float(x); y = float(y)
        bands = h.header.get('BANDS', 'griz')
        for k in range(h.data.shape[0]):
            d = h.data[k].astype(float)
            if not np.isfinite(d).any() or np.all(d == 0):
                out.append(dict(image='Legacy Surveys DR10 stack ' + bands[k], found='no data')); continue
            sm = ndimage.gaussian_filter(d, 1.2 / 0.262 / 2.355)
            m = np.median(sm); sg = 1.4826 * np.median(np.abs(sm - m))
            sn = (sm - m) / sg
            r = int(np.ceil(1.0 / 0.262)); ix, iy = int(round(x)), int(round(y))
            yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
            mk = (xx + ix - x) ** 2 + (yy + iy - y) ** 2 <= (1.0 / 0.262) ** 2
            v = float(sn[iy - r:iy + r + 1, ix - r:ix + r + 1][mk].max())
            # depth: 5 sigma in nanomaggies for a 1.2 arcsec Gaussian matched filter
            g = np.zeros((31, 31)); g[15, 15] = 1; g = ndimage.gaussian_filter(g, 1.2 / 0.262 / 2.355)
            lim = 22.5 - 2.5 * np.log10(5 * sg / g.max())
            out.append(dict(image='Legacy Surveys DR10 stack ' + bands[k], kind='stack of many nights', limit_5sigma_mag=round(float(lim), 2),
                            best_snr_within_1arcsec=round(v, 1), found='source' if v >= 3.5 else 'nothing'))
    except Exception as e:
        out.append(dict(image='Legacy Surveys DR10 stack', found='check failed: %r' % (e,)))
    return out


def ps1_check(field, ra, dec):
    rows = readcsv(os.path.join(BASE, 'cat', 'ps1stack_%s.csv' % field))
    best = None
    for r in rows:
        for a, b in (('raStack', 'decStack'), ('raMean', 'decMean')):
            ra1, de1 = fl(r[a]), fl(r[b])
            if not np.isfinite(ra1) or ra1 < -900:
                continue
            sep = np.hypot((ra1 - ra) * np.cos(np.radians(dec)), de1 - dec) * 3600
            if best is None or sep < best[0]:
                best = (sep, r)
    d = dict(image='Pan-STARRS DR2 stack catalog (catalog only)', kind='stack of many nights', nearest_object_arcsec=None if best is None else round(float(best[0]), 2))
    if best is not None:
        d['nearest_object_mags_gri'] = [round(fl(best[1][k]), 2) for k in ('gPSFMag', 'rPSFMag', 'iPSFMag')]
        d['found'] = 'source' if best[0] <= 1.0 else 'nothing'
    return d


def iso(mjd):
    t = Time(mjd, format='mjd', scale='utc')
    t.precision = 1
    return t.isot


def main():
    results = []
    cache = {}
    others = {}
    for fld, names in OTHER.items():
        if fld != FIELD:
            continue
        cra, cdec, band = (134.869, -3.819, 'i') if fld == 'A' else (166.2345, -0.580, 'r')
        others[fld] = []
        for nm in names:
            p = os.path.join(BASE, 'other2', nm + '.fits')
            if not os.path.exists(p) or os.path.getsize(p) < 20000:
                print('other night missing', nm); continue
            try:
                hb = fits.open(p)[-1].header.get('FILTER', '?')[0]
                im = process(p, cra, cdec, fld, hb, nm)
                if im.psf is None:
                    print('other night no star shape', nm); continue
                others[fld].append(im)
                print('other', nm, hb, 'mjd %.4f' % im.mjd0, 'fwhm %.2f"' % (im.fwhm_px * im.scale), 'tie', im.tie_n, im.tie_order, '%.3f' % im.tie_rms, 'zp %.2f n%d' % (im.zp, im.zp_n), 'bulk', im.bulk, flush=True)
            except Exception as e:
                print('other night failed', nm, repr(e))
    for pid, fn, ra, dec, fld, band in PLACES:
        key = fn
        if key not in cache:
            cache[key] = process(os.path.join(BASE, 'data', fn + '.fits'), 134.869 if fld == 'A' else 166.2345, -3.819 if fld == 'A' else -0.580, fld, band, fn)
            im = cache[key]
            im.blank_all, im.blank_clean = blank_test(im, fld, 3.0 / im.scale)
            print(fn, 'shape', im.d.shape, 'fwhm px %.2f elong %.2f angle %.0f trail %.1f' % (im.fwhm_px, im.elong, im.angle, im.trail_px), 'npsf', im.npsf,
                  'tie n', im.tie_n, 'order', im.tie_order, 'rms %.3f' % im.tie_rms, im.tie_loo, 'zp %.3f +- %.3f n%d' % (im.zp, im.zp_err, im.zp_n), 'bulk', im.bulk, 'noise scale %.2f' % im.noise_scale,
                  'blank n', len(im.blank_all), len(im.blank_clean), 'blank pct 50/90/99', np.percentile(im.blank_clean, [50, 90, 99]).round(2), 'frac>=5', (im.blank_clean >= 5).mean().round(3), flush=True)
        im = cache[key]
        hd = im.hd
        ny, nx = im.d.shape
        x, y = im.sky2pix(ra, dec); x = float(x); y = float(y)
        rad = 3.0 / im.scale
        fwhm_as = im.fwhm_px * im.scale
        e = dict(id=pid, image='CFHT MegaCam %s, extension %s' % (fn, hd.get('EXTNAME', '?')), band=band)
        e['utc_mid'] = iso(im.mjdmid); e['exptime_s'] = round(im.exptime, 3)
        tf = 'MJD-OBS=%s (header comment: start of observation) plus EXPTIME=%s / 2. Check: DATE-OBS=%s UTC-OBS=%s' % (hd['MJD-OBS'], hd['EXPTIME'], hd.get('DATE-OBS'), hd.get('UTC-OBS'))
        if 'UTCEND' in hd:
            tf += ' UTCEND=%s (not used; it is later than start plus EXPTIME)' % hd['UTCEND']
        tf += '. SHUTOPEN and SHUTCLOS are blade travel times of 0.0 ms, not clock times; not used.'
        e['time_fields'] = tf
        e['fwhm_arcsec'] = round(fwhm_as, 3)
        e['gaia_tie'] = dict(n_stars_crossed_by_mask=int(getattr(im, 'tie_masked', 0)), n_stars=int(getattr(im, 'tie_nused', 0)), n_fitted=int(im.tie_n), order=int(im.tie_order), rms_arcsec_per_axis=round(float(im.tie_rms), 4),
                             leave_one_out_rms_by_order=im.tie_loo, header_wcs_bulk_offset_px=[round(v, 2) for v in im.bulk])
        elim = float(im.errmap[min(max(int(round(y)), 0), ny - 1), min(max(int(round(x)), 0), nx - 1)])
        e['limit_5sigma_mag'] = round(im.zp - 2.5 * np.log10(5 * elim), 2)
        e['zero_point'] = dict(zp=round(im.zp, 3), err=round(im.zp_err, 3), source=im.zp_src)
        fails = []; doubts = []
        # edge and mask
        cx0 = float(hd.get('CRPIX1', 0));
        pk = peaks_near(im, x, y, rad, 3.5)
        srcs = []
        for (sn0, px, py) in pk:
            f, wd, sf0 = eval_peak(im, px, py)
            if f is None:
                continue
            best = (wd, 0)
            rr, dd = im.pix2sky(f['x'], f['y'])
            off = np.hypot((rr - ra) * np.cos(np.radians(dec)), dd - dec) * 3600
            snr = f['snr']
            cen = fwhm_as / (2.35 * max(snr, 1))
            tie_err = float(getattr(im, 'tie_err', 0.1))
            floor = 0.02
            err = float(np.sqrt(cen ** 2 + tie_err ** 2 + floor ** 2))
            mag = im.zp - 2.5 * np.log10(f['flux']) if f['flux'] > 0 else None
            # header WCS position for comparison
            rh, dh = im.w.all_pix2world(f['x'], f['y'], 0)
            dhdr = (float((rh - rr) * np.cos(np.radians(dec)) * 3600), float((dh - dd) * 3600))
            # Gaia star near
            g = gaia_at(fld, im.mjdmid)
            gsep = np.hypot((g[:, 0] - rr) * np.cos(np.radians(dec)), g[:, 1] - dd) * 3600
            ix, iy = int(round(f['x'])), int(round(f['y']))
            sf = list(sf0)
            if gsep.min() < 1.5 * fwhm_as:
                sf.append('rule 3: Gaia DR3 star at %.2f arcsec, G=%.1f' % (gsep.min(), g[np.argmin(gsep), 2]))
            # other nights
            on = []
            nfix = 0
            for o in others[fld]:
                ox, oy = o.sky2pix(rr, dd); ox = float(ox); oy = float(oy)
                v = maxsnr(o, ox, oy, 1.0 / o.scale)
                if v is None:
                    on.append(dict(image='CFHT MegaCam ' + o.name, note='place outside cutout')); continue
                lim = o.zp - 2.5 * np.log10(5 * float(o.errmap[int(round(oy)), int(round(ox))]))
                bandn = o.hd.get('FILTER', '?')
                on.append(dict(image='CFHT MegaCam ' + o.name, date=iso(o.mjdmid)[:10], band=bandn, exptime_s=round(o.exptime),
                               limit_5sigma_mag=round(float(lim), 2), best_snr_within_1arcsec=round(v, 1),
                               masked=bool(o.badnear[int(round(oy)), int(round(ox))]),
                               found='source' if v >= 3.5 else 'nothing'))
                if v >= 3.5 and not o.badnear[int(round(oy)), int(round(ox))]:
                    nfix += 1
            lsr = ls_check(fld, rr, dd); on += lsr
            if any(o.get('found') == 'source' for o in lsr):
                nfix += 1
            pr = ps1_check(fld, rr, dd); on.append(pr)
            if pr.get('found') == 'source':
                nfix += 1
            srcs.append(dict(snr=round(float(snr), 2), snr_map=round(sn0, 2), ra_deg=round(rr, 7), dec_deg=round(dd, 7), err_ra_arcsec=round(err, 3), err_dec_arcsec=round(err, 3),
                             offset_from_given_arcsec=round(float(off), 2), mag=None if mag is None else round(float(mag), 2),
                             mag_err=round(float(np.hypot(1.0857 / max(snr, 1), max(im.zp_err, 0.03))), 2),
                             width_ratio=round(float(best[0]), 2), max_pixel_residual_sigma=round(f['maxres'], 1),
                             header_wcs_minus_tie_arcsec=[round(dhdr[0], 3), round(dhdr[1], 3)], x_pix=round(f['x'], 2), y_pix=round(f['y'], 2),
                             nearest_gaia_arcsec=round(float(gsep.min()), 2),
                             centroid_error_method='FWHM/(2.35 S/N); no planted copies (no time)', centroid_err_arcsec=round(float(cen), 3), tie_err_arcsec=round(tie_err, 3),
                             flux=float(f['flux']), snr_without_high_pixels=f.get('snr_without_high_pixels'), n_high_pixels=f.get('n_high_pixels'), false_peak_chance=round(float((im.blank_clean >= sn0).mean()), 4), false_peak_chance_all_places=round(float((im.blank_all >= sn0).mean()), 4),
                             other_nights=on, n_other_fixed=nfix, rule_fails=sf))
        e['n_blank'] = int(len(im.blank_clean)); e['n_blank_all'] = int(len(im.blank_all))
        mv = maxsnr(im, x, y, rad)
        e['best_map_snr_within_3arcsec'] = None if mv is None else round(mv, 2)
        e['given_place_px_from_edges'] = [round(v, 1) for v in (x, y, nx - 1 - x, ny - 1 - y)]
        e['x_pix_given'] = round(x, 1); e['y_pix_given'] = round(y, 1); e['cutout_shape'] = [ny, nx]
        e['sources'] = srcs
        e['shape_stars'] = dict(fwhm_px=round(im.fwhm_px, 2), elongation=round(im.elong, 2), angle_deg_from_x=round(im.angle, 0), trail_px_equiv=round(im.trail_px, 1), n_stars=im.npsf, pixel_scale=round(im.scale, 4))
        # other nights at given place even if no source
        e['other_nights_at_given_place'] = []
        for o in others[fld]:
            ox, oy = o.sky2pix(ra, dec); v = maxsnr(o, float(ox), float(oy), 3.0 / o.scale)
            if v is not None:
                lim = o.zp - 2.5 * np.log10(5 * float(o.errmap[int(round(float(oy))), int(round(float(ox)))]))
                e['other_nights_at_given_place'].append(dict(image='CFHT MegaCam ' + o.name, date=iso(o.mjdmid)[:10], band=o.hd.get('FILTER', '?'), limit_5sigma_mag=round(float(lim), 2), best_snr_within_3arcsec=round(v, 1)))
        results.append(e)
        print(pid, fn, 'given px', round(x, 1), round(y, 1), 'best map snr', e['best_map_snr_within_3arcsec'], 'lim', e['limit_5sigma_mag'])
        for s in srcs:
            print('   src snr %.1f map %.1f off %.2f mag %s width %.1f fpc %.3f/%.3f gaia %.1f maxres %.1f fails %s' % (s['snr'], s['snr_map'], s['offset_from_given_arcsec'], s['mag'], s['width_ratio'], s['false_peak_chance'], s['false_peak_chance_all_places'], s['nearest_gaia_arcsec'], s['max_pixel_residual_sigma'], s['rule_fails']))
            for o in s['other_nights']:
                print('        ', o)
        sys.stdout.flush()
    json.dump(results, open(OUT, 'w'), indent=1)
    # save things for stamps
    import pickle
    st = {}
    for e in results:
        im = cache[e['image'].split()[2].rstrip(',')]
        pl = [q for q in PLACES if q[0] == e['id']][0]
        ra, dec = (e['sources'][0]['ra_deg'], e['sources'][0]['dec_deg']) if e['sources'] else (pl[2], pl[3])
        row = []
        for o in [im] + others[pl[4]]:
            x, y = o.sky2pix(ra, dec); ix, iy = int(round(float(x))), int(round(float(y)))
            h = int(round(6.0 / o.scale))
            pad = np.pad(o.d, h + 2, constant_values=0)
            if -h <= ix < o.d.shape[1] + h and -h <= iy < o.d.shape[0] + h:
                cut = pad[iy + 2:iy + 2 * h + 3, ix + 2:ix + 2 * h + 3]
            else:
                cut = np.zeros((2 * h + 1, 2 * h + 1))
            sg = float(np.median(o.sig))
            row.append((o.name + ' ' + iso(o.mjdmid)[:10] + ' ' + o.hd.get('FILTER', '?')[0], cut / sg))
        st[e['id']] = row
    pickle.dump(st, open(OUT + '.stamps.pkl', 'wb'))


if __name__ == '__main__':
    main()
