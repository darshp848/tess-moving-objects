"""Second, independent measurement. Reads list.json, writes measured.json.
Usage: python measure2.py SCRATCH [name-substring]
Own code throughout: reduction of raw chips, Gaia tie, matched-filter detection,
Gaussian centroid, planted copies for the error. No code shared with three/code."""
import sys, os, json, glob, warnings
import numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
S = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sep.set_extract_pixstack(2000000)
RAD = 10.0   # search radius, arcsec (was 4.0)

def sect(s):
    a = s.strip('[]').replace(',', ':').split(':'); x1, x2, y1, y2 = [int(v) for v in a]
    return slice(y1 - 1, y2), slice(x1 - 1, x2)

def decam_raw(f):
    h = fits.open(f); hd = h[0].header; d = h[0].data.astype(float)
    out = np.zeros_like(d); bad = np.ones(d.shape, bool)
    for a in 'AB':
        ds, bs = sect(hd['DATASEC' + a]), sect(hd['BIASSEC' + a])
        ov = np.median(d[ds[0], bs[1]], axis=1)   # overscan columns, same rows as the data
        out[ds] = (d[ds] - ov[:, None]) * hd['GAIN' + a]
        bad[ds] = d[ds] > 0.9 * hd.get('SATURAT' + a, 60000)
    return out, bad, hd

_flat = {}
def vrflat():
    if 'vr' not in _flat:
        st = []
        for f in sorted(glob.glob(S + '/dlab/c4d_1609*_ori_55.fits')):
            d, b, _ = decam_raw(f); m = np.median(d[~b]); st.append(d / m)
        fl = np.median(st, axis=0); fl[fl < 0.3] = 1
        _flat['vr'] = fl; _flat['nvr'] = len(st)
    return _flat['vr']

def eso_raw(f, ext):
    h = fits.open(f); d = h[ext].data.astype(float)
    ov = np.median(np.r_['1', d[:, 4:44], d[:, 2100:2140]], axis=1)
    d = d - ov[:, None]
    bad = np.ones(d.shape, bool); bad[:4100, 48:2096] = False
    bad |= d > 55000
    return d, bad, h[0].header, h[ext].header

SDSS_GAIN = {'2': dict(g=3.855, r=4.600, i=6.565), '5': dict(g=4.050, r=4.725, i=4.640)}  # e/ADU by camera column, SDSS frame data model
SHIFT = {}   # rough header offset in pixels for frames whose header map is off by more than the search range

def load(e):
    k, n = e['kind'], e['name']
    if k == 'cfht 12k':
        h = fits.open(S + '/old/%s.fits' % n)[0]; hd = h.header; raw = h.data.astype(float)
        bad = np.ones(raw.shape, bool); y, x = sect(hd['DATASEC']); bad[y, x] = False
        bad |= ~np.isfinite(raw) | (raw > 0.9 * 60000); d = np.where(np.isfinite(raw), raw, 0) * 1.6
        d[np.r_[0:y.start, y.stop:raw.shape[0]], :] = np.median(d[~bad]); d[:, np.r_[0:x.start, x.stop:raw.shape[1]]] = np.median(d[~bad])
        ex = float(hd['EXPTIME']); u = [float(v) for v in hd['UTC-OBS'].split(':')]
        t0 = Time(hd['DATE-OBS'] + 'T00:00:00', scale='utc') + (u[0] * 3600 + u[1] * 60 + u[2]) / 86400.
        w = WCS(hd)
        if n in SHIFT: w.wcs.crpix = w.wcs.crpix + np.array(SHIFT[n])
        return d, bad, w, t0 + ex / 2 / 86400., ex, 'header DATE-OBS + UTC-OBS (start, UTC) + EXPTIME/2; EXPTIME=%.1f s' % ex, 'frame as given (bias and flat corrected), 1.6 e/ADU'
    if k == 'sdss frame':
        h = fits.open(S + '/old/%s.fits' % n); hd = h[0].header; q = n.split('-'); g = SDSS_GAIN[q[2]][q[4]]
        cal = float(np.median(h[1].data)); d = h[0].data.astype(float) / cal * g   # nanomaggies -> electrons
        bad = ~np.isfinite(d) | (d > 0.9 * 60000 * g); d = np.where(np.isfinite(d), d, 0); w = WCS(hd)
        row = float(w.all_world2pix(e['ra'], e['dec'], 0, quiet=True)[1]); ex = float(hd['EXPTIME'])
        t = Time(hd['TAI'] / 86400., format='mjd', scale='utc') + (-32. + row * 0.02633 - 26.95) / 86400.
        return d, bad, w, t, ex, 'drift scan: TAI header - 32 s + row x 0.02633 s - 26.95 s, here for the row of the region centre', 'frame as served, nanomaggies turned into electrons (median calibration, gain %.3f)' % g
    if k == 'viewer':
        f = S + '/img/%s.image.fits' % n
        if not os.path.exists(f): f = S + '/sec/img/%s.image.fits' % n
        h = fits.open(f); d = h[1].data.astype(float)
        q = fits.open(f.replace('.image.', '.dq.'))[1].data
        p = h[0].header; hh = h[1].header
        ex = float(p['EXPTIME']); t0 = Time(p['MJD-OBS'], format='mjd', scale='utc')
        how = 'primary header MJD-OBS (shutter open, UTC) + EXPTIME/2; EXPTIME=%.1f s' % ex
        return d, q != 0, WCS(hh), t0 + ex / 2 / 86400., ex, how, 'community-pipeline image from viewer, as served'
    if k == 'noirlab raw':
        ext = e['chip'].split()[1]
        d, bad, hd = decam_raw(S + '/dlab/%s_%s.fits' % (n, ext))
        red = 'raw chip: overscan per row per amplifier, gain, no flat'
        if n.startswith('c4d_1609'):
            d = d / vrflat(); red = 'raw chip: overscan, gain, sky flat from median of %d same-chip VR frames' % _flat['nvr']
        ex = float(hd['EXPTIME']); t0 = Time(hd['MJD-OBS'], format='mjd', scale='utc')
        how = 'header MJD-OBS (UTC, TIMESYS=UTC) + EXPTIME/2; EXPTIME=%.1f s; DATE-OBS=%s' % (ex, hd['DATE-OBS'])
        return d, bad, WCS(hd), t0 + ex / 2 / 86400., ex, how, red
    if k == 'eso raw':
        fs = sorted(glob.glob(S + '/eso/*.fz')); me = S + '/eso/' + n.replace('OMEGA.', '') + '.fz'
        d, bad, p, hh = eso_raw(me, e['chip']); m = np.median(d[~bad])
        st = []
        for f in fs:
            if f == me: continue
            o, ob, _, _ = eso_raw(f, e['chip']); st.append(o / np.median(o[~ob]))
        F = np.median(st, axis=0)
        d = (d / m - F) * m * 2.19 + m * 2.19   # fringe+flat pattern removed additively, e-
        ex = float(p['EXPTIME']); t0 = Time(p['MJD-OBS'], format='mjd', scale='utc')
        how = 'primary header MJD-OBS (=DATE-OBS %s, UTC start) + EXPTIME/2; EXPTIME=%.1f s' % (p['DATE-OBS'], ex)
        return d, bad, WCS(hh), t0 + ex / 2 / 86400., ex, how, 'raw frame: overscan, median of the other %d frames (scaled) subtracted for fringes and flat pattern' % len(st)

def gaia_for(ra, dec):
    best = None
    for f in glob.glob(S + '/gaia/*.npy') + glob.glob(S + '/sec/gaia/*.npy'):
        b = os.path.basename(f)[:-4].split('_'); r0, d0 = float(b[0]), float(b[1]); rad = float(b[2]) if len(b) > 2 else 0.2
        sepd = np.hypot((ra - r0) * np.cos(np.radians(dec)), dec - d0)
        marg = rad - sepd
        if best is None or marg > best[0]: best = (marg, f)
    return np.load(best[1]), best[0]

def tan(ra, dec, ra0, dec0):
    a, d, a0, d0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.cos(d) * np.sin(a - a0) / c; eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c
    return np.degrees(xi) * 3600, np.degrees(eta) * 3600

def untan(xi, eta, ra0, dec0):
    x, y = np.radians(xi / 3600.), np.radians(eta / 3600.); a0, d0 = np.radians(ra0), np.radians(dec0)
    den = np.cos(d0) - y * np.sin(d0)
    ra = a0 + np.arctan2(x, den); dec = np.arctan2((np.sin(d0) + y * np.cos(d0)), np.hypot(x, den))
    return np.degrees(ra) % 360, np.degrees(dec)

def design(x, y, order):
    c = [np.ones_like(x), x, y]
    if order >= 2: c += [x * x, x * y, y * y]
    return np.array(c).T

def gfit(im, x0, y0, sig, free=False, half=None):
    """Gaussian fit in a stamp. fixed circular width, or free elliptical. returns dict"""
    half = half or int(max(4, np.ceil(2.5 * sig)))
    xi, yi = int(round(x0)), int(round(y0))
    if yi - half < 0 or xi - half < 0 or yi + half + 1 > im.shape[0] or xi + half + 1 > im.shape[1]: return None
    st = im[yi - half:yi + half + 1, xi - half:xi + half + 1]
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]
    ok = np.isfinite(st)
    if ok.sum() < 0.7 * st.size: return None
    if not free:
        def res(p):
            m = p[0] * np.exp(-((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / (2 * sig * sig)) + p[3]
            return (m - st)[ok]
        p0 = [np.nanmax(st), x0 - xi, y0 - yi, 0.]
        r = least_squares(res, p0, bounds=([-np.inf, -half, -half, -np.inf], [np.inf, half, half, np.inf]))
        return dict(x=xi + r.x[1], y=yi + r.x[2], flux=r.x[0] * 2 * np.pi * sig * sig, amp=r.x[0])
    def res(p):
        ct, s_ = np.cos(p[5]), np.sin(p[5]); u = (xx - p[1]) * ct + (yy - p[2]) * s_; v = -(xx - p[1]) * s_ + (yy - p[2]) * ct
        m = p[0] * np.exp(-u * u / (2 * p[3] ** 2) - v * v / (2 * p[4] ** 2)) + p[6]
        return (m - st)[ok]
    p0 = [np.nanmax(st), x0 - xi, y0 - yi, sig, sig, 0., 0.]
    r = least_squares(res, p0, bounds=([-np.inf, -half, -half, 0.3, 0.3, -np.pi, -np.inf], [np.inf, half, half, 4 * sig + 2, 4 * sig + 2, np.pi, np.inf]))
    sx, sy = abs(r.x[3]), abs(r.x[4])
    return dict(x=xi + r.x[1], y=yi + r.x[2], sig=np.sqrt(sx * sy), ratio=max(sx, sy) / min(sx, sy))

def gfit2(im, p1, p2, sig):
    """two fixed-width Gaussians fitted together (close pair)"""
    xa, xb = int(min(p1[0], p2[0]) - 3 * sig - 1), int(max(p1[0], p2[0]) + 3 * sig + 2)
    ya, yb = int(min(p1[1], p2[1]) - 3 * sig - 1), int(max(p1[1], p2[1]) + 3 * sig + 2)
    st = im[ya:yb, xa:xb]; yy, xx = np.mgrid[ya:yb, xa:xb]; ok = np.isfinite(st)
    def res(p):
        m = p[6] + p[0] * np.exp(-((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / (2 * sig * sig)) + p[3] * np.exp(-((xx - p[4]) ** 2 + (yy - p[5]) ** 2) / (2 * sig * sig))
        return (m - st)[ok]
    r = least_squares(res, [p1[2], p1[0], p1[1], p2[2], p2[0], p2[1], 0.])
    return r.x

def run(e):
    global RAD
    RAD = float(e.get('radius', 10.0))
    out = dict(id=e.get('id'), name=e['name'], chip=e['chip'], kind=e['kind'], band=e['band'], place=[e['ra'], e['dec']])
    d, bad, w, tmid, ex, how, red = load(e)
    out.update(utc_mid=tmid.utc.isot, exptime_s=ex, time_how=how, reduction=red)
    d = np.ascontiguousarray(d, dtype=np.float32)
    bk = sep.Background(d, mask=bad, bw=96, bh=96)
    im = d - bk.back(); rms = bk.globalrms
    cat = sep.extract(im, 5, err=bk.rms(), mask=bad, minarea=5)
    fl = np.zeros(len(cat), bool)
    for i, c in enumerate(cat):  # reject objects touching bad pixels
        fl[i] = bad[int(c['ymin']):int(c['ymax']) + 1, int(c['xmin']):int(c['xmax']) + 1].any()
    cat = cat[~fl & (cat['a'] / cat['b'] < 1.5) & (cat['flux'] > 0)]
    # Gaia at the epoch
    g, marg = gaia_for(e['ra'], e['dec'])
    dt = tmid.jyear - 2016.0
    pmr = np.nan_to_num(g[:, 2]); pmd = np.nan_to_num(g[:, 3])
    gdec = g[:, 1] + pmd * dt / 3.6e6; gra = g[:, 0] + pmr * dt / 3.6e6 / np.cos(np.radians(g[:, 1]))
    gx, gy = w.all_world2pix(gra, gdec, 0, quiet=True)
    tx0, ty0 = w.all_world2pix(e['ra'], e['dec'], 0, quiet=True)
    ins = (gx > -300) & (gx < d.shape[1] + 300) & (gy > -300) & (gy < d.shape[0] + 300) & np.isfinite(gx)
    gx, gy, gra, gdec, gmag = gx[ins], gy[ins], gra[ins], gdec[ins], g[ins, 4]
    # offset search by pair histogram
    dx = (cat['x'][:, None] - gx[None, :]).ravel(); dy = (cat['y'][:, None] - gy[None, :]).ravel()
    R = 300; m = (abs(dx) < R) & (abs(dy) < R)
    H, xe, ye = np.histogram2d(dx[m], dy[m], bins=2 * R // 3, range=[[-R, R], [-R, R]])
    Hs = gaussian_filter(H, 1.0); ij = np.unravel_index(np.argmax(Hs), H.shape)
    ox, oy = xe[ij[0]] + 1.5, ye[ij[1]] + 1.5
    mm = (abs(dx - ox) < 4.5) & (abs(dy - oy) < 4.5); ox, oy = np.median(dx[mm]), np.median(dy[mm])
    out['header_wcs_offset_px'] = [round(float(ox), 2), round(float(oy), 2)]
    tx, ty = float(tx0 + ox), float(ty0 + oy)
    # star width from sep moments, then gaussian fits
    imn = im.copy(); imn[bad] = np.nan
    sig0 = float(np.median(np.sqrt((cat['a'] ** 2 + cat['b'] ** 2) / 2)))
    # matches
    di = np.hypot(cat['x'][:, None] - gx[None, :] - ox, cat['y'][:, None] - gy[None, :] - oy)
    j = np.argmin(di, axis=1); okm = di[np.arange(len(cat)), j] < 4
    cs, gj = cat[okm], j[okm]
    pos = []
    for c in cs:
        r = gfit(imn, c['x'], c['y'], sig0)
        pos.append((r['x'], r['y'], r['flux']) if r else (np.nan, np.nan, np.nan))
    pos = np.array(pos); xi, eta = tan(gra[gj], gdec[gj], e['ra'], e['dec'])
    scale = 0.263 if e['kind'] != 'eso raw' else 0.214
    rad = 1300
    for it in range(3):
        sel = np.isfinite(pos[:, 0]) & (np.hypot(pos[:, 0] - tx, pos[:, 1] - ty) < rad) & (pos[:, 2] > 0)
        if sel.sum() >= 25 or rad > 4000: break
        rad *= 1.6
    order = 2 if sel.sum() >= 20 else 1
    X = design((pos[:, 0] - tx) / 1000., (pos[:, 1] - ty) / 1000., order)
    keep = sel.copy()
    for it in range(5):
        cx = np.linalg.lstsq(X[keep], xi[keep], rcond=None)[0]; cy = np.linalg.lstsq(X[keep], eta[keep], rcond=None)[0]
        rx, ry = xi - X @ cx, eta - X @ cy
        s = 1.4826 * np.median(np.hypot(rx[keep], ry[keep]))
        keep = sel & (np.hypot(rx, ry) < max(3 * s, 0.05))
    out.update(gaia_n=int(keep.sum()), gaia_scatter_arcsec=[round(float(np.std(rx[keep])), 4), round(float(np.std(ry[keep])), 4)],
               fit_order=order, fit_radius_px=int(rad), gaia_table_margin_deg=round(float(marg), 3))
    nfit = keep.sum(); tie_err = float(np.hypot(np.std(rx[keep]), np.std(ry[keep])) / np.sqrt(2) / np.sqrt(max(nfit - 3 * order, 1)) * np.sqrt(3 * order))
    out['tie_error_at_place_arcsec'] = round(tie_err, 4)
    def pix2sky(x, y):
        Xp = design(np.atleast_1d((x - tx) / 1000.), np.atleast_1d((y - ty) / 1000.), order)
        return untan(Xp @ cx, Xp @ cy, e['ra'], e['dec'])
    # refine target pixel: solve xi=eta=0 linearly
    A = np.array([[cx[1], cx[2]], [cy[1], cy[2]]]) / 1000.; sh = np.linalg.solve(A, [-cx[0], -cy[0]])
    px, py = tx + sh[0], ty + sh[1]
    A = np.array([[cx[1], cx[2]], [cy[1], cy[2]]]) / 1000.
    scale = float(np.sqrt(abs(np.linalg.det(A)))); out['pixel_scale_arcsec'] = round(scale, 4)
    out['place_pixel_xy_0based'] = [round(float(px), 1), round(float(py), 1)]
    if not (30 < px < d.shape[1] - 30 and 30 < py < d.shape[0] - 30):
        out.update(sources=[], note='place is off the chip or within 30 px of the edge'); return out
    # star width and zero point with the same estimators
    st = np.where(keep)[0]; st = st[np.argsort(np.hypot(pos[st, 0] - px, pos[st, 1] - py))][:40]
    ws = [gfit(imn, pos[i, 0], pos[i, 1], sig0, free=True) for i in st]
    sig = float(np.median([r['sig'] for r in ws if r])); out['star_fwhm_arcsec'] = round(2.3548 * sig * scale, 3)
    out['star_axis_ratio_median'] = round(float(np.median([r['ratio'] for r in ws if r])), 3)
    fz = [(gfit(imn, pos[i, 0], pos[i, 1], sig), gmag[gj[i]]) for i in st]
    zp = float(np.median([m_ + 2.5 * np.log10(r['flux']) for r, m_ in fz if r and r['flux'] > 0])); out['zeropoint_gaiaG'] = round(zp, 3)
    # matched filter around the place
    hb = max(100, int(np.ceil(1.6 * RAD / scale))); x0, y0 = int(round(px)), int(round(py))
    ya, yb, xa, xb = max(0, y0 - hb), min(d.shape[0], y0 + hb + 1), max(0, x0 - hb), min(d.shape[1], x0 + hb + 1)
    cut = im[ya:yb, xa:xb].astype(float); cb = bad[ya:yb, xa:xb]
    cz = np.where(cb, 0, cut)
    mf = gaussian_filter(cz, sig) * (4 * np.pi * sig * sig)   # flux estimate for a Gaussian PSF
    med = np.median(mf[~cb]); noise = 1.4826 * np.median(abs(mf[~cb] - med))
    sn = (mf - med) / noise
    out['mf_noise_flux'] = round(float(noise), 2); out['limit_3p5_mag'] = round(zp - 2.5 * np.log10(3.5 * noise), 2)
    yy, xx = np.mgrid[ya:yb, xa:xb]
    rr = np.hypot(xx - px, yy - py) * scale
    pk = (sn == maximum_filter(sn, 5)) & (sn >= 3.5) & (rr <= RAD + 0.5) & ~cb
    out['bad_pixel_fraction_within_radius'] = round(float(cb[rr <= RAD].mean()), 3)
    out['max_sn_within_radius'] = round(float(sn[rr <= RAD].max()), 2)
    out['max_sn_within_1p2arcsec'] = round(float(sn[rr <= 1.2].max()), 2)
    if e.get('probe_only'):
        if e.get('keep_map'): out['_map'] = dict(sn=sn, rr=rr, bad=cb, scale=scale, A=A, px=px, py=py, xa=xa, ya=ya)
        return out
    srcs = []; rng = np.random.default_rng(12345)
    for yy_, xx_ in zip(*np.where(pk)):
        X0, Y0 = xa + xx_, ya + yy_
        r = gfit(imn, X0, Y0, sig)
        if r is None: continue
        f = gfit(imn, r['x'], r['y'], sig, free=True)
        ra, dec = pix2sky(r['x'], r['y'])
        dist = float(np.hypot(*tan(ra[0], dec[0], e['ra'], e['dec'])))
        # planted copies
        dxs = []; tries = 0
        while len(dxs) < 60 and tries < 600:
            tries += 1
            qx, qy = px + rng.uniform(-80, 80), py + rng.uniform(-80, 80)
            ix, iy = int(round(qx)) - xa, int(round(qy)) - ya
            h2 = int(np.ceil(3 * sig)) + 2
            if ix - h2 < 0 or iy - h2 < 0 or ix + h2 >= cut.shape[1] or iy + h2 >= cut.shape[0]: continue
            if np.abs(sn[iy - h2:iy + h2 + 1, ix - h2:ix + h2 + 1]).max() > 3 or cb[iy - h2:iy + h2 + 1, ix - h2:ix + h2 + 1].any(): continue
            Y, Xg = np.mgrid[iy - h2:iy + h2 + 1, ix - h2:ix + h2 + 1]
            add = r['amp'] * np.exp(-((Xg + xa - qx) ** 2 + (Y + ya - qy) ** 2) / (2 * sig * sig))
            add = rng.poisson(np.clip(add, 0, None)) if r['amp'] > 0 else add
            if min(iy + ya, ix + xa) < h2 + 6 or iy + ya + h2 + 7 > imn.shape[0] or ix + xa + h2 + 7 > imn.shape[1]: continue   # stamp off the frame
            sub = imn[iy + ya - h2 - 6:iy + ya + h2 + 7, ix + xa - h2 - 6:ix + xa + h2 + 7].copy()
            sub[6:-6, 6:-6] += add
            # blind start: brightest matched-filter pixel within 2 px of the truth-rounded pixel
            sm = gaussian_filter(np.nan_to_num(sub), sig); c0 = sm.shape[0] // 2
            w_ = sm[c0 - 2:c0 + 3, c0 - 2:c0 + 3]; a_, b_ = np.unravel_index(np.argmax(w_), w_.shape)
            rf = gfit(sub, c0 - 2 + b_, c0 - 2 + a_, sig)
            if rf is None: continue
            dxs.append((rf['x'] - (qx - (ix + xa - h2 - 6)), rf['y'] - (qy - (iy + ya - h2 - 6))))
        dxs = np.array(dxs)
        if len(dxs) >= 10:
            ex_, ey_ = 1.4826 * np.median(abs(dxs - np.median(dxs, 0)), 0) * scale
        else: ex_ = ey_ = np.nan
        # pixel axes -> sky axes (DECam x is along Dec, OmegaCAM x along RA); use the fit matrix
        Aa = abs(A) / scale; era = float(np.hypot(Aa[0, 0] * ex_, Aa[0, 1] * ey_)); edec = float(np.hypot(Aa[1, 0] * ex_, Aa[1, 1] * ey_))
        srcs.append(dict(ra=round(float(ra[0]), 7), dec=round(float(dec[0]), 7), dist_from_place_arcsec=round(dist, 2),
                         sn=round(float(sn[yy_, xx_]), 2), x=round(float(r['x']), 2), y=round(float(r['y']), 2), _amp=float(r['amp']),
                         err_centroid_arcsec=[round(era, 3), round(edec, 3)],
                         err_total_arcsec=[round(float(np.hypot(era, tie_err)), 3), round(float(np.hypot(edec, tie_err)), 3)],
                         n_planted=len(dxs), mag_gaiaG_scale=round(float(zp - 2.5 * np.log10(r['flux'])), 2) if r['flux'] > 0 else None,
                         width_rel_stars=round(float(f['sig'] / sig), 2) if f else None, axis_ratio=round(float(f['ratio']), 2) if f else None))
    for a_ in range(len(srcs)):
        for b_ in range(a_ + 1, len(srcs)):
            sa, sb = srcs[a_], srcs[b_]
            if np.hypot(sa['x'] - sb['x'], sa['y'] - sb['y']) < 3.5 * 2.3548 * sig:
                p = gfit2(imn, (sa['x'], sa['y'], sa['_amp']), (sb['x'], sb['y'], sb['_amp']), sig)
                for s_, k in ((sa, 0), (sb, 3)):
                    ra, dec = pix2sky(p[k + 1], p[k + 2])
                    s_['single_fit_radec'] = [s_['ra'], s_['dec']]
                    s_.update(ra=round(float(ra[0]), 7), dec=round(float(dec[0]), 7), x=round(float(p[k + 1]), 2), y=round(float(p[k + 2]), 2),
                              joint_fit_with_neighbour=True, dist_from_place_arcsec=round(float(np.hypot(*tan(ra[0], dec[0], e['ra'], e['dec']))), 2))
                    if p[k] > 0: s_['mag_gaiaG_scale'] = round(float(zp - 2.5 * np.log10(p[k] * 2 * np.pi * sig * sig)), 2)
    for s_ in srcs: s_['amp'] = round(s_.pop('_amp'), 2)
    if e['kind'] == 'sdss frame':
        t0_ = Time(fits.getheader(S + '/old/%s.fits' % e['name'])['TAI'] / 86400., format='mjd', scale='utc') + (-32. - 26.95) / 86400.
        out['utc_mid'] = (t0_ + py * 0.02633 / 86400.).isot
        for s_ in srcs: s_['utc_mid'] = (t0_ + s_['y'] * 0.02633 / 86400.).isot
    srcs.sort(key=lambda s: -s['sn']); out['sources'] = srcs
    if not srcs: out['note'] = 'nothing at S/N >= 3.5 within the radius'
    return out

if __name__ == '__main__':
    L = json.load(open(HERE + '/list.json')); of = HERE + '/measured.json'
    res = json.load(open(of)) if os.path.exists(of) else []
    done = {r['id']: r for r in res}
    for e in L:
        if len(sys.argv) > 2 and sys.argv[2] not in e['name']: continue
        try: r = run(e)
        except Exception as ex:
            import traceback; traceback.print_exc()
            r = dict(id=e['id'], name=e['name'], error=repr(ex)[:200])
        done[e['id']] = r
        print(e['id'], e['name'], r.get('utc_mid'), 'N', r.get('gaia_n'), r.get('gaia_scatter_arcsec'), 'off', r.get('header_wcs_offset_px'), 'fwhm', r.get('star_fwhm_arcsec'), 'maxsn', r.get('max_sn_within_radius'), flush=True)
        for s in r.get('sources', []): print('   ', s, flush=True)
        json.dump([done[x['id']] for x in L if x['id'] in done], open(of, 'w'), indent=1)
