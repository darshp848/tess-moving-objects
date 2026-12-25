"""Blind measurement of the decamB places. Own star-shape (Moffat) fit, matched-filter S/N map,
own Gaia DR3 tie.  Usage: python3 -I decamB_measure.py DATADIR OUTDIR [ids]"""
import sys, os, json, csv, gzip, io, warnings
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import fftconvolve
from scipy.ndimage import zoom, gaussian_filter, maximum_filter
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.filterwarnings('ignore')
D, OUT = sys.argv[1], sys.argv[2]
PIX = 0.2626
BETA = 3.0
P = {
 'M03': (289885, 'N19', 'g', 163.68476, -4.60121), 'M05': (289629, 'N19', 'g', 163.72632, -4.61035),
 'M08': (289711, 'N19', 'g', 163.71899, -4.60836), 'M20': (289670, 'N19', 'g', 163.72302, -4.60924),
 'M26': (289797, 'N19', 'g', 163.69205, -4.60342), 'M32': (289843, 'N19', 'g', 163.68865, -4.60267),
 'M04': (414278, 'N14', 'r', 162.15485, -6.75277), 'M28': (414278, 'N14', 'r', 162.15746, -6.74423),
 'M06': (193623, 'N20', 'z', 164.40651, -2.39203), 'M16': (193623, 'N20', 'z', 164.40302, -2.38478),
 'M07': (420185, 'N1', 'i', 161.66778, -6.65427), 'M10': (420185, 'N1', 'i', 161.65756, -6.65676),
 'M24': (420184, 'N1', 'i', 161.65737, -6.65655),
 'M11': (286349, 'S5', 'g', 164.20403, -4.69605), 'M19': (286349, 'S5', 'g', 164.1982, -4.69359)}

def moffat(shape, x0, y0, alpha, beta=BETA, sub=3):
    ny, nx = shape
    o = (np.arange(sub) + 0.5) / sub - 0.5
    yy, xx = np.mgrid[0:ny, 0:nx]
    m = np.zeros(shape)
    for dy in o:
        for dx in o:
            r2 = (xx + dx - x0) ** 2 + (yy + dy - y0) ** 2
            m += (1 + r2 / alpha ** 2) ** (-beta)
    return m / sub ** 2 * (beta - 1) / (np.pi * alpha ** 2)

def fwhm_of(alpha): return 2 * alpha * np.sqrt(2 ** (1 / BETA) - 1)

def fitsrc(st, x0, y0, alpha, free_alpha=False, bound=2.5):
    """Fit x, y, flux, bg (and alpha) to stamp st; x0,y0 in stamp coords."""
    def res(p):
        a = p[4] if free_alpha else alpha
        return (st - p[3] - p[2] * moffat(st.shape, p[0], p[1], a)).ravel()
    m0 = moffat(st.shape, x0, y0, alpha)
    bg0 = np.median(st)
    f0 = max(np.sum((st - bg0) * m0) / np.sum(m0 ** 2), 1.0)
    p0 = [x0, y0, f0, bg0] + ([alpha] if free_alpha else [])
    lo = [x0 - bound, y0 - bound, -np.inf, -np.inf] + ([alpha * 0.3] if free_alpha else [])
    hi = [x0 + bound, y0 + bound, np.inf, np.inf] + ([alpha * 3.0] if free_alpha else [])
    r = least_squares(res, p0, bounds=(lo, hi))
    return r.x, res(r.x).reshape(st.shape)

def blockstat(d, bs=32):
    ny, nx = d.shape
    NY, NX = -(-ny // bs) * bs, -(-nx // bs) * bs
    pad = np.full((NY, NX), np.nan, dtype=np.float32); pad[:ny, :nx] = d
    b = pad.reshape(NY // bs, bs, NX // bs, bs).transpose(0, 2, 1, 3).reshape(NY // bs, NX // bs, bs * bs)
    med = np.nanmedian(b, axis=2)
    mad = 1.4826 * np.nanmedian(np.abs(b - med[:, :, None]), axis=2)
    for a in (med, mad):
        bad = ~np.isfinite(a); a[bad] = np.nanmedian(a)
    up = lambda a: zoom(a, bs, order=1)[:ny, :nx]
    return up(med).astype(np.float32), up(mad).astype(np.float32)

def gaia_at(fn, mjd):
    t = np.genfromtxt(fn, delimiter=',', names=True)
    yr = 2000.0 + (mjd - 51544.5) / 365.25
    pmra = np.nan_to_num(t['pmra']); pmde = np.nan_to_num(t['pmdec'])
    dt = yr - t['ref_epoch']
    ra = t['ra'] + pmra * dt / 3.6e6 / np.cos(np.radians(t['dec']))
    de = t['dec'] + pmde * dt / 3.6e6
    return ra, de, t['phot_g_mean_mag']

def tan_proj(ra, de, ra0, de0):
    ra, de, ra0, de0 = map(np.radians, (ra, de, ra0, de0))
    c = np.sin(de0) * np.sin(de) + np.cos(de0) * np.cos(de) * np.cos(ra - ra0)
    xi = np.cos(de) * np.sin(ra - ra0) / c
    eta = (np.cos(de0) * np.sin(de) - np.sin(de0) * np.cos(de) * np.cos(ra - ra0)) / c
    return np.degrees(xi) * 3600, np.degrees(eta) * 3600

def tan_inv(xi, eta, ra0, de0):
    xi, eta = np.radians(xi / 3600), np.radians(eta / 3600); ra0, de0 = np.radians(ra0), np.radians(de0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    de = np.arcsin(np.cos(c) * np.sin(de0) + (eta * np.sin(c) * np.cos(de0) / rho if rho > 0 else 0))
    ra = ra0 + np.arctan2(xi * np.sin(c), rho * np.cos(de0) * np.cos(c) - eta * np.sin(de0) * np.sin(c))
    return np.degrees(ra), np.degrees(de)

def design(x, y, order):
    u, v = (x - 1023) / 1000., (y - 2047) / 1000.
    return np.array([u ** i * v ** j for i in range(order + 1) for j in range(order + 1 - i)]).T

_cache = {}
def chip(e, c, band, gaiafn, ps1fn, full=True):
    key = (e, c)
    if key in _cache: return _cache[key]
    f = fits.open(f'{D}/im_{e}_{c}.fits.gz')
    h0, h1 = f[0].header, f[1].header
    d = f[1].data.astype(np.float32)
    dq = fits.open(f'{D}/dq_{e}_{c}.fits.gz')[1].data
    # dq value 128 is kept as usable for the fit (it marks pixels that differ between exposures); it is counted and reported
    bad = ((dq & ~128) != 0) | ~np.isfinite(d)
    dn = d.copy(); dn[bad] = np.nan
    bg, sig = blockstat(dn)
    ds = d - bg; ds[bad] = 0
    w = WCS(h1)
    R = dict(e=e, c=c, band=band, h0=h0, h1=h1, ds=ds, sig=sig, bad=bad, wcs=w, dq=dq)
    exptime = float(h0['EXPTIME'])
    t0 = Time(h0['DATE-OBS'], scale='utc')
    R['exptime'] = exptime; R['t_start'] = t0
    R['t_mid'] = t0 + exptime / 2 / 86400.
    R['mjdobs_diff_s'] = (float(h0['MJD-OBS']) - t0.mjd) * 86400 if 'MJD-OBS' in h0 else None
    R['openshut_diff_s'] = (Time(h0['OPENSHUT'], scale='utc').mjd - t0.mjd) * 86400 if 'OPENSHUT' in h0 else None
    mjd = R['t_mid'].mjd
    sat = float(h1.get('SATURATE', 40000))
    # stars from Gaia through the header WCS
    gra, gde, gmag = gaia_at(gaiafn, mjd)
    gx, gy = w.all_world2pix(gra, gde, 0)
    ny, nx = d.shape
    on = (gx > 20) & (gx < nx - 20) & (gy > 20) & (gy < ny - 20)
    R['gaia'] = (gra[on], gde[on], gmag[on], gx[on], gy[on])
    a0 = float(h1.get('FWHM', 4.5)) / (2 * np.sqrt(2 ** (1 / BETA) - 1))
    stars = []
    idx = np.where(on & (gmag > 15.5) & (gmag < 20.7))[0]
    for i in idx:
        ix, iy = int(round(gx[i])), int(round(gy[i]))
        sl = (slice(iy - 10, iy + 11), slice(ix - 10, ix + 11))
        st = ds[sl]
        if bad[sl].any() or d[sl].max() > 0.6 * sat: continue
        try:
            p, rr = fitsrc(st, gx[i] - ix + 10, gy[i] - iy + 10, a0, free_alpha=True)
        except Exception: continue
        s = float(np.median(sig[sl]))
        m = moffat(st.shape, p[0], p[1], p[4])
        snr = p[2] * np.sqrt(np.sum(m ** 2)) / s
        if snr < 15: continue
        stars.append((i, p[0] + ix - 10, p[1] + iy - 10, p[2], p[4], snr, gra[i], gde[i], gmag[i]))
    stars = np.array(stars)
    R['nstars'] = len(stars)
    if len(stars) < 5:
        R['alpha'] = a0; R['psf_from'] = 'header FWHM (too few stars)'
    else:
        br = stars[stars[:, 5] > 40] if (stars[:, 5] > 40).sum() >= 8 else stars
        R['alpha'] = float(np.median(br[:, 4])); R['psf_from'] = f'median Moffat width of {len(br)} stars'
        R['star_width_scatter'] = float(1.4826 * np.median(np.abs(br[:, 4] / R['alpha'] - 1)))
    alpha = R['alpha']; R['fwhm_px'] = fwhm_of(alpha)
    # second pass: fixed-shape flux and centre for stars
    st2 = []
    for s_ in stars:
        ix, iy = int(round(s_[1])), int(round(s_[2]))
        sl = (slice(iy - 10, iy + 11), slice(ix - 10, ix + 11))
        p, rr = fitsrc(ds[sl], s_[1] - ix + 10, s_[2] - iy + 10, alpha)
        st2.append((p[0] + ix - 10, p[1] + iy - 10, p[2], s_[5], s_[6], s_[7], s_[8]))
    st2 = np.array(st2); R['stars'] = st2
    # Gaia tie
    ra0, de0 = w.all_pix2world(1023, 2047, 0); R['ra0'], R['de0'] = float(ra0), float(de0)
    tie = dict(n=0, order=None, rms=None, source='header WCS only')
    if len(st2) >= 10:
        xi, eta = tan_proj(st2[:, 4], st2[:, 5], ra0, de0)
        hx, hy = w.all_world2pix(st2[:, 4], st2[:, 5], 0)
        keep = np.hypot(st2[:, 0] - hx, st2[:, 1] - hy) < 1.5 / PIX
        for it in range(3):
            A = design(st2[keep, 0], st2[keep, 1], 1)
            rx = xi[keep] - A @ np.linalg.lstsq(A, xi[keep], rcond=None)[0]
            ry = eta[keep] - A @ np.linalg.lstsq(A, eta[keep], rcond=None)[0]
            rr = np.hypot(rx, ry); s = 1.4826 * np.median(rr)
            k2 = rr < max(3 * s, 0.1)
            if k2.all(): break
            ki = np.where(keep)[0]; keep[ki[~k2]] = False
        best = None
        for order in (1, 2, 3):
            A = design(st2[keep, 0], st2[keep, 1], order)
            if A.shape[0] < A.shape[1] + 5: continue
            Hd = np.einsum('ij,ji->i', A, np.linalg.pinv(A))
            cx = np.linalg.lstsq(A, xi[keep], rcond=None)[0]; cy = np.linalg.lstsq(A, eta[keep], rcond=None)[0]
            lx = (xi[keep] - A @ cx) / (1 - Hd); ly = (eta[keep] - A @ cy) / (1 - Hd)
            loo = float(np.sqrt(np.mean(lx ** 2 + ly ** 2) / 2))
            rms = float(np.sqrt(np.mean((xi[keep] - A @ cx) ** 2 + (eta[keep] - A @ cy) ** 2) / 2))
            if best is None or loo < best['loo'] * 0.97:
                best = dict(order=order, loo=loo, rms=rms, cx=cx, cy=cy, n=int(keep.sum()), npar=A.shape[1])
        if best:
            tie = dict(n=best['n'], order=best['order'], rms=round(best['rms'], 4), loo_rms=round(best['loo'], 4),
                       source='own fit to Gaia DR3 at epoch', cx=best['cx'], cy=best['cy'], npar=best['npar'])
    R['tie'] = tie
    # zero point from Pan-STARRS DR2 mean PSF magnitudes, same band
    zp, zpe, nz, zsrc = None, None, 0, None
    try:
        t = np.genfromtxt(ps1fn, delimiter=',', names=True)
        pm = t[band + 'MeanPSFMag']; ok = (pm > 15) & (pm < 21) & (t['nDetections'] > 5)
        pra, pde, pm = t['raMean'][ok], t['decMean'][ok], pm[ok]
        zs = []
        for s_ in st2:
            dd = np.hypot((pra - s_[4]) * np.cos(np.radians(s_[5])), pde - s_[5]) * 3600
            j = np.argmin(dd)
            if dd[j] < 0.6 and s_[2] > 0: zs.append(pm[j] + 2.5 * np.log10(s_[2]))
        if len(zs) >= 8:
            zs = np.array(zs); zp = float(np.median(zs)); nz = len(zs)
            zpe = float(1.4826 * np.median(np.abs(zs - zp)) / np.sqrt(nz)); zsrc = f'Pan-STARRS DR2 mean PSF {band}, {nz} stars, no color term'
    except Exception as ex: R['zp_err_msg'] = str(ex)
    if zp is None and 'MAGZERO' in h0:
        zp = float(h0['MAGZERO']); zpe = 0.1; zsrc = 'header MAGZERO (not checked against stars)'
    R['zp'], R['zp_err'], R['zp_src'] = zp, zpe, zsrc
    # matched-filter S/N map
    k = moffat((31, 31), 15, 15, alpha); k /= k.sum()
    R['sumP2'] = float(np.sum(k ** 2))
    cv = fftconvolve(ds, k[::-1, ::-1], mode='same')
    R['snr'] = (cv / (sig * np.sqrt(R['sumP2']))).astype(np.float32)
    okm = fftconvolve((~bad).astype(np.float32), np.ones((9, 9), np.float32) / 81., mode='same')
    R['clean'] = okm > 0.999
    _cache[key] = R
    return R

def sky(R, x, y):
    t = R['tie']
    hra, hde = R['wcs'].all_pix2world(x, y, 0)
    if t['order'] is None: return float(hra), float(hde), float(hra), float(hde)
    A = design(np.array([x]), np.array([y]), t['order'])
    ra, de = tan_inv(float((A @ t['cx'])[0]), float((A @ t['cy'])[0]), R['ra0'], R['de0'])
    return float(ra), float(de), float(hra), float(hde)

def peaks(R, x0, y0, rad_px, thr):
    ny, nx = R['snr'].shape
    r = int(np.ceil(rad_px)) + 1
    ix, iy = int(round(x0)), int(round(y0))
    y1, y2, x1, x2 = max(iy - r, 0), min(iy + r + 1, ny), max(ix - r, 0), min(ix + r + 1, nx)
    if y2 <= y1 or x2 <= x1: return [], None
    s = R['snr'][y1:y2, x1:x2]
    yy, xx = np.mgrid[y1:y2, x1:x2]
    inside = np.hypot(xx - x0, yy - y0) <= rad_px
    if not inside.any(): return [], None
    mx = float(s[inside].max())
    loc = (s == maximum_filter(s, size=max(3, int(R['fwhm_px']) | 1))) & inside & (s >= thr)
    out = sorted([(float(s[j, i]), int(xx[j, i]), int(yy[j, i])) for j, i in zip(*np.where(loc))], reverse=True)
    return out, mx

def blank_stats(R, rad_px, n=400, seed=1):
    rng = np.random.default_rng(seed)
    ny, nx = R['snr'].shape
    pos, neg = [], []
    r = int(np.ceil(rad_px))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; disk = np.hypot(xx, yy) <= rad_px
    tries = 0
    while len(pos) < n and tries < 20 * n:
        tries += 1
        x, y = rng.integers(30, nx - 30), rng.integers(30, ny - 30)
        if not R['clean'][y - r:y + r + 1, x - r:x + r + 1][disk].all(): continue
        s = R['snr'][y - r:y + r + 1, x - r:x + r + 1][disk]
        pos.append(s.max()); neg.append(-s.min())
    return np.array(pos), np.array(neg)

def measure_source(R, px, py, rng):
    """Refined fit of one peak; planted copies for centroid error and width range."""
    alpha = R['alpha']; ds = R['ds']; hw = 8
    ix, iy = int(round(px)), int(round(py))
    sl = (slice(iy - hw, iy + hw + 1), slice(ix - hw, ix + hw + 1))
    st = ds[sl]; s = float(np.median(R['sig'][sl]))
    p, rr = fitsrc(st, px - ix + hw, py - iy + hw, alpha, bound=2.0)
    m = moffat(st.shape, p[0], p[1], alpha)
    ferr = s / np.sqrt(np.sum(m ** 2))
    snr = p[2] / ferr
    pw, _ = fitsrc(st, p[0], p[1], alpha, free_alpha=True, bound=2.0)
    x, y = p[0] + ix - hw, p[1] + iy - hw
    o = dict(x=float(x), y=float(y), flux=float(p[2]), flux_err=float(ferr), snr=float(snr),
             width_ratio=float(pw[4] / alpha), max_resid_sigma=float((rr / s).max()), sig=s)
    yy, xx = np.mgrid[sl]
    near = np.hypot(xx - x, yy - y) <= R['fwhm_px']
    o['masked_within_1fwhm'] = int(R['bad'][sl][near].sum())
    o['dq128_within_1fwhm'] = int((R['dq'][sl][near] == 128).sum())
    near3 = np.hypot(xx - x, yy - y) <= 3 * R['fwhm_px']
    o['dq_values_within_3fwhm'] = sorted(set(int(v) for v in R['dq'][sl][near3] if v != 0))
    ny, nx = ds.shape
    o['edge_px'] = float(min(x, y, nx - 1 - x, ny - 1 - y))
    # planted copies
    dxs, dys, wr = [], [], []
    tries = 0
    while len(dxs) < 60 and tries < 600:
        tries += 1
        cx = int(np.clip(ix + rng.integers(-250, 251), 40, nx - 41)); cy = int(np.clip(iy + rng.integers(-250, 251), 40, ny - 41))
        sl2 = (slice(cy - hw, cy + hw + 1), slice(cx - hw, cx + hw + 1))
        if not R['clean'][sl2].all() or R['snr'][sl2].max() > 2.5: continue
        tx, ty = hw + rng.uniform(-0.5, 0.5), hw + rng.uniform(-0.5, 0.5)
        st2 = ds[sl2] + p[2] * moffat(st.shape, tx, ty, alpha)
        try:
            q, _ = fitsrc(st2, tx + rng.normal(0, 0.7), ty + rng.normal(0, 0.7), alpha, bound=2.5)
            qw, _ = fitsrc(st2, q[0], q[1], alpha, free_alpha=True, bound=2.0)
        except Exception: continue
        dxs.append(q[0] - tx); dys.append(q[1] - ty); wr.append(qw[4] / alpha)
    if len(dxs) >= 20:
        o['cen_err_x_px'] = float(1.4826 * np.median(np.abs(np.array(dxs) - np.median(dxs))))
        o['cen_err_y_px'] = float(1.4826 * np.median(np.abs(np.array(dys) - np.median(dys))))
        o['width_range95'] = [float(np.percentile(wr, 2.5)), float(np.percentile(wr, 97.5))]
        o['cen_from'] = f'{len(dxs)} planted copies'
    else:
        e_ = R['fwhm_px'] / (2.35 * max(snr, 1)); o['cen_err_x_px'] = o['cen_err_y_px'] = float(e_)
        o['width_range95'] = None; o['cen_from'] = 'FWHM/(2.35 S/N)'
    return o

def lim5(R, x, y):
    if R['zp'] is None: return None
    ix, iy = int(np.clip(round(x), 0, R['sig'].shape[1] - 1)), int(np.clip(round(y), 0, R['sig'].shape[0] - 1))
    s = float(R['sig'][iy, ix])
    # flux error of the unit-sum star shape: s / sqrt(sum P^2)
    return float(R['zp'] - 2.5 * np.log10(5 * s / np.sqrt(R['sumP2'])))

def do_place(pid, plan):
    e, c, band, ra_g, de_g = P[pid]
    gfn, pfn = f'{D}/gaia_{e}_{c}.csv', f'{D}/ps1mean_{e}_{c}.csv'
    rng = np.random.default_rng(abs(hash(pid)) % 2 ** 31)
    out = dict(id=pid, image=f'Blanco DECam exposure {e} detector {c} (Legacy Surveys viewer, Community Pipeline single-CCD image)', band=band)
    try:
        R = chip(e, c, band, gfn, pfn)
    except Exception as ex:
        out.update(label='not measured', doubts=f'image could not be read: {ex}'); return out
    t = R['tie']
    x0, y0 = [float(v) for v in R['wcs'].all_world2pix(ra_g, de_g, 0)]
    rad = 3.0 / PIX
    pos, neg = blank_stats(R, rad)
    pk, mx = peaks(R, x0, y0, rad, 3.3)
    fw = R['fwhm_px'] * PIX
    out.update(utc_mid=R['t_mid'].isot[:21], exptime_s=R['exptime'],
               time_fields=('primary header DATE-OBS (start of exposure, UTC, TIMESYS=UTC) plus half of EXPTIME; '
                            f'MJD-OBS differs from DATE-OBS by {R["mjdobs_diff_s"]:.2f} s, OPENSHUT by '
                            f'{R["openshut_diff_s"] if R["openshut_diff_s"] is None else round(R["openshut_diff_s"], 2)} s'),
               fwhm_arcsec=round(fw, 3), psf=R['psf_from'], limit_5sigma_mag=None if lim5(R, x0, y0) is None else round(lim5(R, x0, y0), 2),
               zero_point=dict(value=R['zp'], err=R['zp_err'], source=R['zp_src']),
               gaia_tie=dict(n=t['n'], order=t['order'], rms_arcsec=t.get('rms'), loo_rms_arcsec=t.get('loo_rms'), source=t['source']),
               n_blank=int(len(pos)), given_pixel=[round(x0, 1), round(y0, 1)], best_snr_map_within_3arcsec=None if mx is None else round(mx, 2),
               in_dr10_stack=None)
    tg = plan[pid]['target']
    if tg: out['in_dr10_stack'] = (not tg['cut'])
    ny, nx = R['ds'].shape
    if not (10 <= x0 < nx - 10 and 10 <= y0 < ny - 10):
        out.update(label='not usable', doubts='given place is within 10 pixels of the chip edge or off the chip'); return out
    gra, gde, gmag, gx, gy = R['gaia']
    srcs = []
    for s_, px, py in pk:
        try: o = measure_source(R, px, py, rng)
        except Exception as ex: continue
        if o['snr'] < 3.5: continue
        if any(np.hypot(o['x'] - q['x'], o['y'] - q['y']) < R['fwhm_px'] for q in srcs): continue
        ra, de, hra, hde = sky(R, o['x'], o['y'])
        o['ra'], o['dec'] = ra, de
        o['hdr_minus_own'] = [(hra - ra) * 3600 * np.cos(np.radians(de)), (hde - de) * 3600]
        o['off'] = float(np.hypot((ra - ra_g) * np.cos(np.radians(de)), de - de_g) * 3600)
        if o['off'] > 3.0: continue
        o['off_ra_dec'] = [float((ra - ra_g) * np.cos(np.radians(de)) * 3600), float((de - de_g) * 3600)]
        dg = np.hypot(gx - o['x'], gy - o['y'])
        o['gaia_within_1p5fwhm'] = int((dg < 1.5 * R['fwhm_px']).sum())
        o['nearest_gaia_arcsec'] = float(dg.min() * PIX) if len(dg) else None
        o['fpc'] = float((pos >= o['snr']).mean()); o['fpc_neg'] = float((neg >= o['snr']).mean())
        fails = []
        lo, hi = 0.7, 1.4
        if o['snr'] < 8 and o['width_range95']:
            lo, hi = min(lo, o['width_range95'][0]), max(hi, o['width_range95'][1])
        o['width_allowed'] = [round(lo, 2), round(hi, 2)]
        if not (lo <= o['width_ratio'] <= hi): fails.append(f'rule 2 shape: width ratio {o["width_ratio"]:.2f} outside {lo:.2f} to {hi:.2f}')
        if o['gaia_within_1p5fwhm']: fails.append('rule 3: Gaia DR3 star within 1.5 FWHM')
        if o['edge_px'] < 10: fails.append('rule 5: within 10 pixels of the edge')
        if o['masked_within_1fwhm']: fails.append('rule 5: masked pixel within 1 FWHM')
        if o['dq128_within_1fwhm']: fails.append(f'rule 5: {o["dq128_within_1fwhm"]} pixels with mask value 128 within 1 FWHM')
        if o['max_resid_sigma'] > 5: fails.append(f'rule 5: one pixel {o["max_resid_sigma"]:.1f} sigma above the fit')
        o['fails'] = fails
        if R['zp'] is not None and o['flux'] > 0:
            o['mag'] = float(R['zp'] - 2.5 * np.log10(o['flux']))
            o['mag_err'] = float(np.hypot(1.0857 / o['snr'], R['zp_err'] or 0.1))
        srcs.append(o)
    # other nights
    others = []
    targets = [(o['ra'], o['dec']) for o in srcs]
    for q in plan[pid]['others']:
        nm = f'DECam exposure {q["expnum"]} {q["ccd"]} {q["band"]} {q["exptime"]:.0f} s, {q["date"]}'
        try:
            R2 = chip(q['expnum'], q['ccd'], q['band'], gfn, pfn)
        except Exception as ex:
            others.append(dict(image=nm, found=f'not read: {ex}')); continue
        gx2, gy2 = [float(v) for v in R2['wcs'].all_world2pix(ra_g, de_g, 0)]
        pk2, mx2 = peaks(R2, gx2, gy2, 3.0 / PIX, 3.5)
        l5 = lim5(R2, gx2, gy2)
        en = dict(image=nm, kind='single exposure, other night', fwhm_arcsec=round(R2['fwhm_px'] * PIX, 2),
                  limit_5sigma_mag=None if l5 is None else round(l5, 2), zero_point_source=R2['zp_src'],
                  hours_from_measured=round((R2['t_mid'].mjd - R['t_mid'].mjd) * 24, 1),
                  place_clean=bool(R2['clean'][int(np.clip(gy2, 0, R2['clean'].shape[0]-1)), int(np.clip(gx2, 0, R2['clean'].shape[1]-1))]),
                  max_snr_within_3arcsec_of_given=None if mx2 is None else round(mx2, 2), at_sources=[])
        for (ra, de) in targets:
            sx, sy = [float(v) for v in R2['wcs'].all_world2pix(ra, de, 0)]
            _, m1 = peaks(R2, sx, sy, 1.0 / PIX, 3.5)
            en['at_sources'].append(None if m1 is None else round(m1, 2))
        others.append(en)
    # Legacy Surveys DR10 stack image
    try:
        hd = fits.open(f'{D}/lsstack_{pid}.fits')[0]
        wst = WCS(hd.header).celestial
        cube = hd.data if hd.data.ndim == 3 else hd.data[None]
        bands = str(hd.header.get('BANDS', 'griz')).strip()
        en = dict(image='Legacy Surveys DR10 stack image cutout (many nights)', kind='stack', bands=bands,
                  holds_measured_exposure=out['in_dr10_stack'], max_snr_within_3arcsec_of_given={}, at_sources=[])
        fl = []
        for b_ in range(cube.shape[0]):
            im = np.nan_to_num(cube[b_].astype(float))
            if not np.any(im): fl.append(None); continue
            g = gaussian_filter(im, 1.2 / 2.355 / 0.262)
            sd = 1.4826 * np.median(np.abs(g - np.median(g)))
            fl.append((g - np.median(g)) / sd if sd > 0 else None)
        def stmax(ra, de, rad):
            sx, sy = [float(v) for v in wst.all_world2pix(ra, de, 0)]
            yy, xx = np.mgrid[0:cube.shape[1], 0:cube.shape[2]]
            ins = np.hypot(xx - sx, yy - sy) <= rad / 0.262
            return {bands[i] if i < len(bands) else str(i): (None if f_ is None or not ins.any() else round(float(f_[ins].max()), 1)) for i, f_ in enumerate(fl)}
        en['max_snr_within_3arcsec_of_given'] = stmax(ra_g, de_g, 3.0)
        for (ra, de) in targets: en['at_sources'].append(stmax(ra, de, 1.0))
        others.append(en)
    except Exception as ex:
        others.append(dict(image='Legacy Surveys DR10 stack image cutout', found=f'not checked: {ex}'))
    # Pan-STARRS DR2 stack catalog
    try:
        rows = list(csv.DictReader(open(f'{D}/ps1stack_{pid}.csv')))
        en = dict(image='Pan-STARRS DR2 stack catalog (catalog only, many nights 2009-2014)', kind='stack catalog', at_sources=[], n_rows_within_7arcsec=len(rows))
        def near(ra, de, rad):
            res = []
            for r_ in rows:
                try: rr_, dd_ = float(r_['raMean']), float(r_['decMean'])
                except Exception: continue
                sep = np.hypot((rr_ - ra) * np.cos(np.radians(de)), dd_ - de) * 3600
                if sep <= rad:
                    mg = {b_: r_.get(b_ + 'PSFMag') for b_ in 'griz'}
                    res.append(dict(sep_arcsec=round(float(sep), 2), psf_mags=mg))
            return res
        en['within_3arcsec_of_given'] = near(ra_g, de_g, 3.0)
        for (ra, de) in targets: en['at_sources'].append(near(ra, de, 1.0))
        others.append(en)
    except Exception as ex:
        others.append(dict(image='Pan-STARRS DR2 stack catalog', found=f'not checked: {ex}'))
    out['other_nights'] = others
    if tg:
        out['same_night_in_stack'] = sorted(set(q['band'] for q in plan[pid]['all'] if abs(q['mjd'] - tg['mjd']) < 20 / 24. and not q['cut']))
        out['same_night_exposures'] = [f"{q['expnum']} {q['ccd']} {q['band']}{' (cut from DR10)' if q['cut'] else ''}" for q in plan[pid]['all'] if abs(q['mjd'] - tg['mjd']) < 20 / 24. and q['expnum'] != tg['expnum']]
    out['_srcs'] = srcs
    out['_R'] = dict(alpha=R['alpha'], x0=x0, y0=y0)
    return out

def stamp(R, x, y, hw=20):
    ix, iy = int(round(x)), int(round(y))
    ny, nx = R['ds'].shape
    o = np.zeros((2 * hw + 1, 2 * hw + 1), np.float32)
    y1, y2, x1, x2 = max(iy - hw, 0), min(iy + hw + 1, ny), max(ix - hw, 0), min(ix + hw + 1, nx)
    if y2 > y1 and x2 > x1:
        o[y1 - iy + hw:y2 - iy + hw, x1 - ix + hw:x2 - ix + hw] = R['ds'][y1:y2, x1:x2] / R['sig'][y1:y2, x1:x2]
    return o

if __name__ == '__main__':
    ids = sys.argv[3].split(',') if len(sys.argv) > 3 else list(P)
    plan = json.load(open(f'{D}/plan.json'))
    plan['M04']['others'] = [q for q in plan['M04']['others'] if q['expnum'] != 820539] + [q for q in plan['M28']['others'] if q['expnum'] == 803305]
    plan['M04']['dropped'] = 'DECam exposure 820539 S27 r 175 s 2019-02-07: viewer answered status 500 three times, not used'
    res = {}
    for pid in ids:
        try:
            o = do_place(pid, plan)
        except Exception as ex:
            import traceback; traceback.print_exc()
            o = dict(id=pid, label='not measured', doubts=f'program error: {ex}')
        # stamps
        try:
            e, c, band, ra_g, de_g = P[pid]
            sts = {}
            R = _cache.get((e, c))
            if R is not None:
                x0, y0 = [float(v) for v in R['wcs'].all_world2pix(ra_g, de_g, 0)]
                sts['measured'] = stamp(R, x0, y0)
                for q in plan[pid]['others']:
                    R2 = _cache.get((q['expnum'], q['ccd']))
                    if R2 is not None:
                        a, b = [float(v) for v in R2['wcs'].all_world2pix(ra_g, de_g, 0)]
                        sts[f'{q["expnum"]}{q["ccd"]} {q["date"]}'] = stamp(R2, a, b)
                np.savez(f'{OUT}/stamps_{pid}.npz', **{k.replace(' ', '_'): v for k, v in sts.items()})
        except Exception as ex: print('stamp fail', pid, ex)
        o.pop('_R', None)
        json.dump(o, open(f'{OUT}/raw_{pid}.json', 'w'), indent=1, default=lambda v: v.tolist() if hasattr(v, 'tolist') else str(v))
        print('done', pid, 'nsrc', len(o.get('_srcs', [])), [(round(s['snr'], 1), round(s['off'], 2)) for s in o.get('_srcs', [])], flush=True)
        # free memory of chips not needed by later ids
        need = set()
        for p2 in ids[ids.index(pid) + 1:]:
            need.add((P[p2][0], P[p2][1])); need |= {(q['expnum'], q['ccd']) for q in plan[p2]['others']}
        for k in list(_cache):
            if k not in need: del _cache[k]
