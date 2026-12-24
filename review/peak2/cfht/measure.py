"""Reviewer's blind measurement of peak 3 in 11 DECam CCD images.
For each image: mid-exposure time from the image header, prediction from orbit.py, Gaia DR3 stars moved to the
image date (proper motion + parallax), own star centroids (fixed-width circular Gaussian, the same estimator as
for the object), own linear tie, object centroid, injections, PS1 zero point.
Usage: measure.py [index ...]   -> writes /home/user/work-r/peak3/out/meas_<expnum>.json and stamps .npz"""
import sys, os, json, gzip, warnings, numpy as np, sep
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, maximum_filter
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbit, fetch
OUT = '/home/user/work-r/peak2cfht/out/'; os.makedirs(OUT, exist_ok=True)
AS = 3600.0
SEARCH_R = 2.5   # arcsec, search radius around the given place (s17 rule)

def dq_file(expnum, ccd, layer):
    f = fetch.D + f'dq-{expnum}-{ccd}.fits'
    if not os.path.exists(f):
        b = fetch.get(f'https://www.legacysurvey.org/viewer/dq-data/{layer}/decam-{expnum}-{ccd}').content
        if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        open(f, 'wb').write(b)
    return f

def tan_fwd(ra, de, ra0, de0):
    """gnomonic projection, degrees in, arcsec out (xi east, eta north)"""
    a, d, a0, d0 = map(np.radians, (ra, de, ra0, de0))
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.cos(d) * np.sin(a - a0) / c; eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c
    return np.degrees(xi) * AS, np.degrees(eta) * AS
def tan_inv(xi, eta, ra0, de0):
    x, y = np.radians(xi / AS), np.radians(eta / AS); a0, d0 = np.radians(ra0), np.radians(de0)
    den = np.cos(d0) - y * np.sin(d0)
    a = a0 + np.arctan2(x, den); d = np.arctan2((np.sin(d0) + y * np.cos(d0)) * np.cos(a - a0), den)
    return np.degrees(a) % 360, np.degrees(d)

def gaia_at_epoch(g, utc_jd):
    """Gaia DR3 (epoch 2016.0, ICRS) -> astrometric place seen from the telescope at the image date"""
    obs, tdb = orbit.obs_bary(utc_jd); X, Y, Z = obs[0]; dt = (tdb[0] - 2457389.0) / 365.25
    a, d = np.radians(g['ra']), np.radians(g['dec'])
    plx = np.where(np.isfinite(g['parallax']), g['parallax'], 0.0)
    dra = g['pmra'] * dt + plx * (X * np.sin(a) - Y * np.cos(a))                      # mas, on sky (x cos dec)
    dde = g['pmdec'] * dt + plx * (X * np.cos(a) * np.sin(d) + Y * np.sin(a) * np.sin(d) - Z * np.cos(d))
    ra = g['ra'] + dra / 3.6e6 / np.cos(d); de = g['dec'] + dde / 3.6e6
    era = np.hypot(g['ra_error'], g['pmra_error'] * dt) / 1000; ede = np.hypot(g['dec_error'], g['pmdec_error'] * dt) / 1000
    return ra, de, era, ede, dt

def gfit(img, bad, x0, y0, sig, noise, gain, half=None, free_sig=False, lock=None):
    """circular Gaussian + flat background, least squares on good pixels.
    returns dict(x,y,amp,bkg,sig, ex,ey,eamp, chi2r, npix) or None. lock = max shift allowed (px)."""
    half = half or int(np.ceil(3.2 * sig)); xi, yi = int(round(x0)), int(round(y0))
    if yi - half < 0 or xi - half < 0 or yi + half + 1 > img.shape[0] or xi + half + 1 > img.shape[1]: return None
    s = img[yi - half:yi + half + 1, xi - half:xi + half + 1].astype(float); b = bad[yi - half:yi + half + 1, xi - half:xi + half + 1]
    yy, xx = np.mgrid[yi - half:yi + half + 1, xi - half:xi + half + 1]
    ok = ~b & np.isfinite(s)
    if ok.sum() < 0.8 * ok.size: return None
    core = (np.hypot(xx - x0, yy - y0) < 1.5 * sig)
    if (~ok & core).any(): return None
    a0 = max(s[ok].max(), 3 * noise)
    def model(p):
        sg = p[4] if free_sig else sig
        return p[2] * np.exp(-((xx - p[0]) ** 2 + (yy - p[1]) ** 2) / (2 * sg * sg)) + p[3]
    p0 = [x0, y0, a0, np.median(s[ok])] + ([sig] if free_sig else [])
    lock = lock or half * 0.7
    lo = [x0 - lock, y0 - lock, -np.inf, -np.inf] + ([0.5] if free_sig else []); hi = [x0 + lock, y0 + lock, np.inf, np.inf] + ([8.0] if free_sig else [])
    # noise model: background rms plus photon noise of the source
    for it in range(2):
        m = model(p0) - p0[3] if it else np.clip(s - p0[3], 0, None) * 0
        w = 1 / np.sqrt(noise ** 2 + np.clip(m, 0, None) / gain)
        try: r = least_squares(lambda p: ((model(p) - s) * w)[ok], p0, bounds=(lo, hi), x_scale='jac')
        except Exception: return None
        p0 = list(r.x)
    J = r.jac
    try: cov = np.linalg.inv(J.T @ J)
    except Exception: return None
    e = np.sqrt(np.diag(cov)); chi2r = (r.fun ** 2).sum() / max(1, ok.sum() - len(p0))
    return dict(x=r.x[0], y=r.x[1], amp=r.x[2], bkg=r.x[3], sig=(r.x[4] if free_sig else sig), ex=e[0], ey=e[1], eamp=e[2], chi2r=chi2r, npix=int(ok.sum()))

def linfit(U, V, XI, ETA, w, obj_uv, order=1):
    """weighted fit (XI,ETA) = poly(U,V); returns coeffs, predicted (xi,eta) at obj, formal error at obj"""
    def design(u, v):
        cols = [np.ones_like(u), u, v]
        if order == 2: cols += [u * u, u * v, v * v]
        return np.array(cols).T
    A = design(U, V); W = w[:, None]
    N = (A * W).T @ A; Ni = np.linalg.inv(N)
    cx = Ni @ (A * W).T @ XI; cy = Ni @ (A * W).T @ ETA
    g = design(np.atleast_1d(obj_uv[0]), np.atleast_1d(obj_uv[1]))[0]
    return cx, cy, A, float(g @ cx), float(g @ cy), float(np.sqrt(g @ Ni @ g)), g

def robust_tie(U, V, XI, ETA, sx, sy, obj_uv, order=1, floor0=0.010):
    """iterated 3-sigma clipped weighted fit with an added error floor chosen so reduced chi2 = 1"""
    keep = np.ones(len(U), bool); floor = floor0
    for it in range(12):
        s2 = 0.5 * (sx ** 2 + sy ** 2) + floor ** 2; w = 1 / s2
        cx, cy, A, px, py, ef, g = linfit(U[keep], V[keep], XI[keep], ETA[keep], w[keep], obj_uv, order)
        Af = np.array([np.ones_like(U), U, V] + ([U * U, U * V, V * V] if order == 2 else [])).T
        rx = XI - Af @ cx; ry = ETA - Af @ cy
        npar = 3 * (2 if order == 2 else 1); n = keep.sum()
        chi2 = ((rx[keep] ** 2 + ry[keep] ** 2) / s2[keep]).sum() / max(1, 2 * n - 2 * npar)
        if chi2 > 1.05 and it < 11: floor = np.sqrt(floor ** 2 + (chi2 - 1) * np.median(s2[keep])); continue_ = True
        else: continue_ = False
        new = np.hypot(rx, ry) < 3.0 * np.sqrt(2 * s2) * max(1.0, np.sqrt(chi2)) if False else (np.hypot(rx, ry) < 3.0 * np.sqrt(2 * s2))
        if it < 2: new = np.hypot(rx, ry) < max(0.25, 3 * 1.48 * np.median(np.hypot(rx, ry)[keep]))   # first passes: clip gross outliers
        if (new == keep).all() and not continue_: break
        if new.sum() >= max(6, npar + 3): keep = new
    n = int(keep.sum()); wk = w[keep]
    rmsx = float(np.sqrt((rx[keep] ** 2).mean())); rmsy = float(np.sqrt((ry[keep] ** 2).mean()))
    wrmsx = float(np.sqrt((wk * rx[keep] ** 2).sum() / wk.sum())); wrmsy = float(np.sqrt((wk * ry[keep] ** 2).sum() / wk.sum()))
    return dict(cx=cx, cy=cy, xi=px, eta=py, etie=ef * max(1.0, np.sqrt(chi2)), n=n, keep=keep, rx=rx, ry=ry, rmsx=rmsx, rmsy=rmsy,
                wrmsx=wrmsx, wrmsy=wrmsy, floor=float(floor), chi2r=float(chi2))

def run(idx):
    name, filt, expnum, ccd, layer = fetch.IMAGES[idx]
    warn = []
    h = fits.open(fetch.ccd_file(expnum, ccd, layer)); P = h[0].header; E = h[-1].header; raw = h[-1].data.astype(np.float32)
    dq = fits.open(dq_file(expnum, ccd, layer))[-1].data
    bad = (dq != 0) | ~np.isfinite(raw)
    wcs = WCS(E)
    # ---- time: from the image header
    t_open = Time(P['OPENSHUT'], scale='utc'); t_do = Time(P['DATE-OBS'], scale='utc'); exptime = float(P['EXPTIME'])
    t_mid = t_open + exptime / 2 / 86400
    if abs((t_open - t_do).sec) > 1.2 or (t_open - t_do).sec < 0: warn.append('OPENSHUT minus DATE-OBS = %.2f s (unusual); mid time uses OPENSHUT' % (t_open - t_do).sec)
    if name.startswith('('): name = 'expnum %d (2024-04-01; archive file name not in the header)' % expnum
    # ---- prediction
    pra, pde, pr = orbit.predict(t_mid.jd); pra, pde = pra[0], pde[0]
    px0, py0 = map(float, wcs.all_world2pix(pra, pde, 0))
    # ---- background, noise
    data = np.where(bad, np.nanmedian(raw), raw).astype(np.float32)
    bkg = sep.Background(data, mask=bad, bw=128, bh=128); sub = data - bkg.back(); rms_map = bkg.rms()
    sky = float(np.median(bkg.back())); grms = float(bkg.globalrms)
    gain = float(np.clip(sky / grms ** 2, 0.5, 10))   # effective e-/unit from sky level vs sky noise
    # ---- sources
    obj = sep.extract(sub, 5.0, err=grms, mask=bad, minarea=6)
    sat = float(E.get('SATURATE', 40000))
    # ---- Gaia
    ny, nx = raw.shape; rc, dc = map(float, wcs.all_pix2world(nx / 2, ny / 2, 0))
    g = fetch.gaia(rc, dc, 0.19, f'{expnum}_{ccd}')
    g = g[np.isfinite(g['pmra'])]
    gra, gde, gera, gede, dt = gaia_at_epoch(g, t_mid.jd)
    gx, gy = wcs.all_world2pix(gra, gde, 0)
    ins = (gx > 12) & (gx < nx - 12) & (gy > 12) & (gy < ny - 12)
    g, gra, gde, gera, gede, gx, gy = g[ins], gra[ins], gde[ins], gera[ins], gede[ins], gx[ins], gy[ins]
    # global offset between header WCS and Gaia (the header WCS may be poor)
    dx = obj['x'][None, :] - gx[:, None]; dy = obj['y'][None, :] - gy[:, None]
    m = (abs(dx) < 80) & (abs(dy) < 80)
    H, xe, ye = np.histogram2d(dx[m], dy[m], bins=80, range=[[-80, 80], [-80, 80]])
    i, j = np.unravel_index(H.argmax(), H.shape); ox, oy = xe[i] + 1, ye[j] + 1
    mm = m & (abs(dx - ox) < 3) & (abs(dy - oy) < 3); ox, oy = np.median(dx[mm]), np.median(dy[mm])
    # ---- PSF width from bright clean stars (free-width fits)
    sig0 = float(E.get('FWHM', 4.5)) / 2.355; sigs = []
    cand = []
    for k in range(len(g)):
        d2 = np.hypot(obj['x'] - gx[k] - ox, obj['y'] - gy[k] - oy); q = d2.argmin()
        if d2[q] > 3.5: continue
        # isolation: no other detection within 12 px
        if (np.hypot(obj['x'] - obj['x'][q], obj['y'] - obj['y'][q]) < 12).sum() > 1: continue
        if obj['peak'][q] + sky > 0.6 * sat: continue
        cand.append((k, q))
    for k, q in cand:
        if obj['peak'][q] > 30 * grms:
            f = gfit(sub, bad, obj['x'][q], obj['y'][q], sig0, grms, gain, half=int(np.ceil(4 * sig0)), free_sig=True)
            if f: sigs.append(f['sig'])
    sig = float(np.median(sigs)) if len(sigs) >= 3 else sig0
    if len(sigs) < 3: warn.append('PSF width from header FWHM (fewer than 3 bright clean stars)')
    # ---- star centroids, same estimator as the object
    S = []
    for k, q in cand:
        f = gfit(sub, bad, obj['x'][q], obj['y'][q], sig, grms, gain, lock=3.0)
        if f is None or f['amp'] < 5 * f['eamp']: continue
        S.append((k, f['x'], f['y'], f['ex'], f['ey'], f['amp'], f['eamp'], f['chi2r']))
    S = np.array(S); k = S[:, 0].astype(int)
    sx, sy, sex, sey, samp = S[:, 1], S[:, 2], S[:, 3], S[:, 4], S[:, 5]
    # ---- tie.  tangent point = predicted place.
    xi, eta = tan_fwd(gra[k], gde[k], pra, pde)
    # (B) header TPV used only as a distortion shape: pixel -> header-WCS tangent coords (u,v), then own linear fit to Gaia
    hr, hd = wcs.all_pix2world(sx, sy, 0); u, v = tan_fwd(hr, hd, pra, pde)
    scale = 0.2626
    egx = np.hypot(sey * scale, gera[k]); egy = np.hypot(sex * scale, gede[k])   # CCD y runs along RA, x along Dec (to first order)
    rad = np.hypot(xi, eta) / 60.0
    return dict(locals())

def tie_and_object(L, radius_B=6.0, radius_A=4.0):
    wcs, sub, bad, sig, grms, gain = L['wcs'], L['sub'], L['bad'], L['sig'], L['grms'], L['gain']
    pra, pde, sx, sy, u, v, xi, eta, egx, egy, rad, warn = (L[n] for n in 'pra pde sx sy u v xi eta egx egy rad warn'.split())
    def tieB(objx, objy, radius, order=1):
        s = rad < radius
        if s.sum() < 12: s = rad < 1e9
        hr, hd = wcs.all_pix2world(objx, objy, 0); ou, ov = tan_fwd(float(hr), float(hd), pra, pde)
        T = robust_tie(u[s], v[s], xi[s], eta[s], egx[s], egy[s], (ou, ov), order); T['sel'] = np.where(s)[0]; return T
    def tieA(objx, objy, radius, order=1):
        s = rad < radius
        if s.sum() < 8: s = rad < 2 * radius
        T = robust_tie((sx[s] - objx) * 0.2626, (sy[s] - objy) * 0.2626, xi[s], eta[s], egx[s], egy[s], (0.0, 0.0), order); T['sel'] = np.where(s)[0]; return T
    # ---- where is the prediction in pixels, by our own tie (iterate the inverse)
    x, y = L['px0'] + L['ox'], L['py0'] + L['oy']
    for _ in range(3):
        T = tieB(x, y, 1e9)
        # numerical inverse: shift by residual using approximate scale/orientation from the header CD
        hr, hd = wcs.all_pix2world([x, x + 1, x], [y, y, y + 1], 0); uu, vv = tan_fwd(hr, hd, pra, pde)
        Jm = np.array([[uu[1] - uu[0], uu[2] - uu[0]], [vv[1] - vv[0], vv[2] - vv[0]]])
        d = np.linalg.solve(Jm, [-T['xi'], -T['eta']]); x, y = x + d[0], y + d[1]
    predx, predy = x, y
    # ---- search a box of 5 arcsec radius around the prediction
    half = 60; xi0, yi0 = int(round(predx)), int(round(predy))
    y0, y1, x0, x1 = max(0, yi0 - half), min(sub.shape[0], yi0 + half + 1), max(0, xi0 - half), min(sub.shape[1], xi0 + half + 1)
    st = np.where(bad[y0:y1, x0:x1], 0, sub[y0:y1, x0:x1]).astype(float)
    ker = sig; sm = gaussian_filter(st, ker); nsm = 1.48 * np.median(abs(sm - np.median(sm))); snm = (sm - np.median(sm)) / nsm
    yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(xx - predx, yy - predy) * 0.2626
    pk = (snm == maximum_filter(snm, 5)) & (snm > 3.5) & (rr < SEARCH_R)
    peaks = sorted([(float(snm[a, b]), int(xx[a, b]), int(yy[a, b]), float(rr[a, b])) for a, b in zip(*np.where(pk))], reverse=True)
    res = dict(pred_xy=[predx, predy], peaks_in_search=[dict(sn_smoothed=p[0], x=p[1], y=p[2], dist_arcsec=p[3]) for p in peaks])
    if not peaks: res['found'] = False; return res, None, st, (x0, y0)
    lrms = float(1.48 * np.median(abs(st - np.median(st))))
    f = gfit(sub, bad, peaks[0][1], peaks[0][2], sig, lrms, gain, lock=3.0)
    if f is None: res['found'] = False; res['why'] = 'fit failed (masked pixels or edge)'; return res, None, st, (x0, y0)
    res['found'] = True
    ties = dict(B6=tieB(f['x'], f['y'], radius_B), Ball=tieB(f['x'], f['y'], 1e9), Ball_quad=tieB(f['x'], f['y'], 1e9, 2),
                A4=tieA(f['x'], f['y'], radius_A), A6=tieA(f['x'], f['y'], 6.0), Aall_quad=tieA(f['x'], f['y'], 1e9, 2))
    res['fit'] = f; res['local_rms'] = lrms
    return res, ties, st, (x0, y0)

def inject_test(L, f, lrms, n=80, seed=1):
    """inject Gaussians of the object's fitted flux at random sub-pixel places nearby; refit after a blind peak search"""
    sub, bad, sig, gain = L['sub'], L['bad'], L['sig'], L['gain']; rng = np.random.default_rng(seed)
    objs = L['obj']; out = []; tries = 0
    while len(out) < n and tries < 3000:
        tries += 1
        x = f['x'] + rng.uniform(-250, 250); y = f['y'] + rng.uniform(-250, 250)
        if np.hypot(x - f['x'], y - f['y']) < 25: continue
        h = 14; xi, yi = int(round(x)), int(round(y))
        if yi - h < 0 or xi - h < 0 or yi + h + 1 > sub.shape[0] or xi + h + 1 > sub.shape[1]: continue
        if bad[yi - h:yi + h + 1, xi - h:xi + h + 1].any(): continue
        if (np.hypot(objs['x'] - x, objs['y'] - y) < 14).any(): continue
        yy, xx = np.mgrid[yi - h:yi + h + 1, xi - h:xi + h + 1]
        st = sub[yi - h:yi + h + 1, xi - h:xi + h + 1].astype(float)
        sm0 = gaussian_filter(st, sig)
        if sm0[h - 4:h + 5, h - 4:h + 5].max() > 3.0 * 1.48 * np.median(abs(sm0 - np.median(sm0))): continue   # keep to empty sky
        im = sub.copy(); im[yi - h:yi + h + 1, xi - h:xi + h + 1] = st + f['amp'] * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig * sig))
        sm = gaussian_filter(im[yi - h:yi + h + 1, xi - h:xi + h + 1].astype(float), sig)
        a, b = np.unravel_index(sm[h - 6:h + 7, h - 6:h + 7].argmax(), (13, 13))
        ff = gfit(im, bad, xi - 6 + b, yi - 6 + a, sig, lrms, gain, lock=3.0)
        if ff is None: continue
        out.append((ff['x'] - x, ff['y'] - y, ff['amp'] / f['amp']))
    out = np.array(out)
    if len(out) < 10: return None
    rs = lambda v: float(1.48 * np.median(abs(v - np.median(v))))
    return dict(n=len(out), sx=rs(out[:, 0]), sy=rs(out[:, 1]), mx=float(np.median(out[:, 0])), my=float(np.median(out[:, 1])),
                rms_x=float(out[:, 0].std()), rms_y=float(out[:, 1].std()), amp_ratio_med=float(np.median(out[:, 2])), amp_ratio_sd=rs(out[:, 2]),
                frac_within_1px=float((np.hypot(out[:, 0], out[:, 1]) < 1 / 0.2626 * 0.2626 * 4).mean()))

def photometry(L, f):
    """zero point from Legacy Surveys DR10 point-source magnitudes of the tie stars, same Gaussian flux estimator as for the object"""
    filt = L['filt']; k = L['k']
    if os.environ.get('S7_NOPHOT'): return dict(error='not measured: no Legacy Surveys DR10 catalogue coverage at these places (low galactic latitude) and Data Lab was returning errors')
    try: p = fetch.lsdr10(L['rc'], L['dc'], 0.19, f"{L['expnum']}_{L['ccd']}")
    except Exception as e: return dict(error='catalogue query failed: %s' % str(e)[:100])
    g = L['g'][k]; samp = L['samp']
    pm = np.array(p['mag_' + filt], float); synth = ''
    if filt == 'i' and not np.isfinite(pm).any():
        # no i-band in Legacy Surveys DR10 here: i from r and z by the stellar locus fitted on 1796 point sources of the peak 3 fields (scatter 0.016 mag)
        rz = np.array(p['mag_r'], float) - np.array(p['mag_z'], float)
        pm = np.where((rz > 0) & (rz < 2.5), np.array(p['mag_z'], float) - 0.0136 + 0.3544 * rz - 0.0270 * rz ** 2, np.nan)
        synth = '; no DR10 i here, so i = z - 0.0136 + 0.3544 (r-z) - 0.0270 (r-z)^2 (locus fitted on the peak 3 fields, scatter 0.016)'
    zps = []; cds = np.cos(np.radians(L['dc']))
    for i in range(len(g)):
        d = np.hypot((p['ra'] - L['gra'][k][i]) * cds, p['dec'] - L['gde'][k][i]) * AS; q = d.argmin()
        if d[q] < 1.0 and np.isfinite(pm[q]) and 17.0 < pm[q] < 20.8 and samp[i] > 0: zps.append(pm[q] + 2.5 * np.log10(samp[i]))
    zps = np.array(zps)
    if len(zps) < 4: return dict(error='too few catalogue stars (%d)' % len(zps))
    zp = float(np.median(zps)); sd = float(1.48 * np.median(abs(zps - zp)))
    mag = zp - 2.5 * np.log10(f['amp']); em = float(np.hypot(1.0857 * f['eamp'] / f['amp'], sd / np.sqrt(len(zps))))
    return dict(mag=float(mag), mag_err=em, zp_amp=zp, zp_scatter=sd, n_cat=int(len(zps)),
                tied_to='Legacy Surveys DR10 tractor point-source %s magnitudes (DECam system, AB) of %d Gaia tie stars with %s 17.0-20.8, from Data Lab table ls_dr10.tractor; no colour term' % (filt, len(zps), filt) + synth)

def main(idx):
    L = run(idx); res, ties, st, (x0, y0) = tie_and_object(L)
    P = L['P']; name = L['name']
    out = dict(exposure=name, expnum=int(L['expnum']), ccd=L['ccd'], filter=L['filt'], layer=L['layer'],
               date_obs=P['DATE-OBS'], openshut=P['OPENSHUT'], exptime_s=L['exptime'], mid_utc=L['t_mid'].isot, mid_mjd_utc=float(L['t_mid'].mjd),
               time_source='image primary header: OPENSHUT + EXPTIME/2 (header of the CCD file served by the Legacy Surveys viewer)',
               airmass=float(P.get('AIRMASS', np.nan)), psf_sigma_px=L['sig'], psf_fwhm_arcsec=L['sig'] * 2.355 * 0.2626, n_psf_stars=len(L['sigs']),
               sky=L['sky'], sky_rms=L['grms'], eff_gain=L['gain'], header_wcscal=str(P.get('WCSCAL')), header_wcs_offset_px=[float(L['ox']), float(L['oy'])],
               pred_radec=[float(L['pra']), float(L['pde'])], dist_au=float(L['pr'][0]), n_gaia_matched=int(len(L['sx'])), gaia_source=fetch.GAIA_SOURCE.get(f"{L['expnum']}_{L['ccd']}"), gaia_dt_yr=float(L['dt']), warnings=L['warn'])
    out.update({k: v for k, v in res.items() if k != 'fit'})
    if res.get('found'):
        f = res['fit']; lrms = res['local_rms']; out['fit'] = f; out['sn'] = float(f['amp'] / f['eamp'])
        out['edge_dist_px'] = float(min(f['x'], f['y'], L['nx'] - 1 - f['x'], L['ny'] - 1 - f['y']))
        inj = inject_test(L, f, lrms); out['injection'] = inj
        T = {}
        for kname, t in ties.items():
            ra, de = tan_inv(t['xi'], t['eta'], L['pra'], L['pde'])
            # colour trend of residuals among kept stars
            sel = t['sel'][t['keep']]; col = L['g'][L['k']][sel]['bp_rp']; okc = np.isfinite(col)
            cs = [float('nan')] * 2
            if okc.sum() > 6:
                cs = [float(np.polyfit(col[okc], t['rx'][t['keep']][okc], 1)[0]), float(np.polyfit(col[okc], t['ry'][t['keep']][okc], 1)[0])]
            T[kname] = dict(ra=float(ra), dec=float(de), n=t['n'], rms_xi=t['rmsx'], rms_eta=t['rmsy'], wrms_xi=t['wrmsx'], wrms_eta=t['wrmsy'],
                            tie_err=float(t['etie']), floor=t['floor'], chi2r=t['chi2r'], colour_slope_xi_eta_arcsec_per_mag=cs,
                            med_bp_rp=float(np.nanmedian(col)) if okc.any() else None, max_radius_arcmin=float(L['rad'][sel].max()))
        out['ties'] = T
        # pixel -> sky linear map for centroid error conversion (from the B fit and header shape)
        w = L['wcs']; hr, hd = w.all_pix2world([f['x'], f['x'] + 1, f['x']], [f['y'], f['y'], f['y'] + 1], 0); uu, vv = tan_fwd(hr, hd, L['pra'], L['pde'])
        Jm = np.array([[uu[1] - uu[0], uu[2] - uu[0]], [vv[1] - vv[0], vv[2] - vv[0]]]); out['pix_to_sky'] = Jm.tolist()
        out['phot'] = photometry(L, f)
        np.savez_compressed(OUT + f'stamp_{L["expnum"]}.npz', st=st.astype(np.float32), x0=x0, y0=y0, fx=f['x'], fy=f['y'], px=res['pred_xy'][0], py=res['pred_xy'][1], sig=L['sig'])
    else:
        np.savez_compressed(OUT + f'stamp_{L["expnum"]}.npz', st=st.astype(np.float32), x0=x0, y0=y0, fx=np.nan, fy=np.nan, px=res['pred_xy'][0], py=res['pred_xy'][1], sig=L['sig'])
    json.dump(out, open(OUT + f'meas_{L["expnum"]}.json', 'w'), indent=1, default=float)
    return out

if __name__ == '__main__':
    for i in ([int(a) for a in sys.argv[1:]] or range(len(fetch.IMAGES))):
        o = main(i)
        print('==', o['exposure'], o['ccd'], o['filter'], 'mid', o['mid_utc'], 'psf sig %.2f px' % o['psf_sigma_px'], 'gaia matched', o['n_gaia_matched'],
              'hdr wcs', o['header_wcscal'], 'offset px', np.round(o['header_wcs_offset_px'], 2), 'gain %.2f' % o['eff_gain'], flush=True)
        print('   peaks:', [(round(p['sn_smoothed'], 1), round(p['dist_arcsec'], 2)) for p in o['peaks_in_search']], 'found', o.get('found'), o.get('why', ''))
        if o.get('found'):
            f = o['fit']; print('   xy %.2f %.2f +- %.2f %.2f px, S/N %.1f, edge %.0f px, inj:' % (f['x'], f['y'], f['ex'], f['ey'], o['sn'], o['edge_dist_px']),
                                o['injection'] and {k: round(v, 2) for k, v in o['injection'].items()})
            c = np.cos(np.radians(o['pred_radec'][1])); b = o['ties']['B6']
            for kn, t in o['ties'].items():
                print('   %-9s RA %.6f Dec %.6f  d(B6) %+.3f %+.3f"  n %d rms %.3f %.3f tie_err %.3f floor %.3f col %s Rmax %.1f' % (kn, t['ra'], t['dec'], (t['ra'] - b['ra']) * c * AS, (t['dec'] - b['dec']) * AS,
                      t['n'], t['rms_xi'], t['rms_eta'], t['tie_err'], t['floor'], np.round(t['colour_slope_xi_eta_arcsec_per_mag'], 3), t['max_radius_arcmin']))
            print('   O-C vs lead orbit: %+.2f %+.2f arcsec' % ((b['ra'] - o['pred_radec'][0]) * c * AS, (b['dec'] - o['pred_radec'][1]) * AS), ' phot', o['phot'])
