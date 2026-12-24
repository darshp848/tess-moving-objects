"""Reviewer's measurement at a predicted place in one single-CCD cutout. Gaia DR3 (with proper motion) fixes the frame; Legacy Surveys DR9 north
catalogue stars (type PSF) give the magnitude zero point. Usage: measure.py [tag ...]"""
import json, os, sys, io, time, glob, numpy as np, requests, warnings
from astropy.io import fits; from astropy.wcs import WCS; from astropy.table import Table
from scipy.ndimage import gaussian_filter, median_filter, maximum_filter
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
W = '/home/user/work/fu_review2/data/'; S = requests.Session(); S.headers['User-Agent'] = 'python-requests'
def gaia(ra, de, tag):
    f = W + f'gaia_{tag}.csv'
    if not os.path.exists(f):
        c = np.cos(np.radians(de)); q = ("select source_id,ra,dec,pmra,pmdec,phot_g_mean_mag from gaiadr3.gaia_source where ra between %.5f and %.5f and dec between %.5f and %.5f"
             % (ra - .13 / c, ra + .13 / c, de - .13, de + .13))
        for k in range(4):
            try:
                r = S.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=(15, 120))
                if r.status_code == 200 and r.text.startswith('source_id'): open(f, 'w').write(r.text); break
            except Exception as e: print(' gaia err', repr(e)[:80])
            time.sleep(3 * 2 ** k)
    return np.genfromtxt(f, delimiter=',', names=True)
def tractor(ra, de, tag):
    f = W + f'cat_{tag}.fits'
    if not os.path.exists(f):
        c = np.cos(np.radians(de))
        r = S.get('https://www.legacysurvey.org/viewer/ls-dr9-north/cat.fits', params=dict(ralo='%.5f' % (ra - .08 / c), rahi='%.5f' % (ra + .08 / c), declo='%.5f' % (de - .08), dechi='%.5f' % (de + .08)), timeout=(15, 120))
        open(f, 'wb').write(r.content)
    return Table.read(f)
def gfit(a, x, y, n=7, sig=None):
    """Round Gaussian + constant. Returns x, y, sigma, flux, ok"""
    xi, yi = int(round(x)), int(round(y))
    if xi < n or yi < n or xi >= a.shape[1] - n or yi >= a.shape[0] - n: return None
    q = a[yi - n:yi + n + 1, xi - n:xi + n + 1].astype('f8'); Y, X = np.mgrid[-n:n + 1, -n:n + 1]
    if not np.isfinite(q).all(): return None
    def res(p):
        s = sig if sig else abs(p[4]) + .3
        return (p[0] * np.exp(-((X - p[1]) ** 2 + (Y - p[2]) ** 2) / (2 * s * s)) + p[3] - q).ravel()
    p0 = [q[n, n] - np.median(q), x - xi, y - yi, np.median(q)] + ([] if sig else [1.5])
    r = least_squares(res, p0); p = r.x; s = sig if sig else abs(p[4]) + .3
    return xi + p[1], yi + p[2], s, 2 * np.pi * s * s * p[0], p[0]
def load(f):
    h = fits.open(f)[0]; a = np.array(h.data, 'f4'); hd = h.header; w = WCS(hd)
    bad = ~np.isfinite(a) | (a == 0)
    a = np.where(bad, np.nan, a); n = 100; b = np.zeros_like(a)
    for y in range(0, a.shape[0], n):
        for x in range(0, a.shape[1], n):
            q = a[y:y + n, x:x + n]; b[y:y + n, x:x + n] = np.nanmedian(q) if np.isfinite(q).any() else 0
    b = gaussian_filter(b, n / 2)
    return np.where(bad, 0, a - b), bad, w, hd
def frame(a, bad, w, hd, ra0, de0, tag, mjd):
    """Gaia stars -> linear correction of the header WCS near the place. Returns function sky->cut pixel, star sigma, rms, n"""
    g = gaia(ra0, de0, tag); g = g[np.isfinite(g['pmra']) & (g['phot_g_mean_mag'] > 15.5) & (g['phot_g_mean_mag'] < 20.3)]
    dt = (mjd - 57388.5) / 365.25            # Gaia DR3 epoch 2016.0
    de = g['dec'] + g['pmdec'] * dt / 3.6e6; ra = g['ra'] + g['pmra'] * dt / 3.6e6 / np.cos(np.radians(g['dec']))
    x, y = w.all_world2pix(ra, de, 0); x = x - hd['RV_X0']; y = y - hd['RV_Y0']
    st = []
    for i in range(len(x)):
        if not (12 < x[i] < a.shape[1] - 12 and 12 < y[i] < a.shape[0] - 12): continue
        xi, yi = int(round(x[i])), int(round(y[i])); q = a[yi - 6:yi + 7, xi - 6:xi + 7]
        if bad[yi - 6:yi + 7, xi - 6:xi + 7].any(): continue
        j = np.unravel_index(np.argmax(gaussian_filter(q, 1.2)), q.shape)
        r = gfit(a, xi - 6 + j[1], yi - 6 + j[0])
        if r is None or r[4] <= 0 or not (.6 < r[2] < 4): continue
        st.append((x[i], y[i], r[0], r[1], r[2], r[3], g['phot_g_mean_mag'][i]))
    st = np.array(st)
    if len(st) < 6: return None
    sg = np.median(st[:, 4]); ok = abs(st[:, 4] - sg) < .25 * sg
    for it in range(4):
        A = np.c_[np.ones(ok.sum()), st[ok, 0], st[ok, 1]]
        cx = np.linalg.lstsq(A, st[ok, 2] - st[ok, 0], rcond=None)[0]; cy = np.linalg.lstsq(A, st[ok, 3] - st[ok, 1], rcond=None)[0]
        B = np.c_[np.ones(len(st)), st[:, 0], st[:, 1]]; rs = np.hypot(st[:, 2] - st[:, 0] - B @ cx, st[:, 3] - st[:, 1] - B @ cy)
        ok = (abs(st[:, 4] - sg) < .25 * sg) & (rs < max(3 * np.median(rs[ok]), .3))
    def to_pix(r, d):
        px, py = w.all_world2pix(r, d, 0); px = px - hd['RV_X0']; py = py - hd['RV_Y0']
        return px + cx[0] + cx[1] * px + cx[2] * py, py + cy[0] + cy[1] * px + cy[2] * py
    return to_pix, sg, float(np.sqrt(np.mean(rs[ok] ** 2) / 2)), int(ok.sum()), (float(cx[0]), float(cy[0]))
def measure(f, ra0, de0, band, tag, rad=1.0, full=True, stamp=None):
    a, bad, w, hd = load(f); out = dict(file=os.path.basename(f))
    if hd.get('RV_OFF'): out['fail'] = 'place off the chip'; return out
    mjd = hd['MJD-OBS'] + hd['EXPTIME'] / 2 / 86400; out.update(mjd_mid_header=mjd, exptime=hd['EXPTIME'], date_obs=hd['DATE-OBS'])
    fr = frame(a, bad, w, hd, ra0, de0, tag, mjd)
    if fr is None: out['fail'] = 'too few Gaia stars'; return out
    to_pix, sg, rms_pix, ng, sh = fr
    sc = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    out.update(pixscale=sc, star_fwhm_arcsec=2.3548 * sg * sc, gaia_rms_arcsec=rms_pix * sc, n_gaia=ng, wcs_shift_px=sh)
    G = gaussian_filter(a, sg); sd = 1.4826 * np.median(abs(G[~bad] - np.median(G[~bad]))); SN = (G - np.median(G[~bad])) / sd; SN[bad] = 0
    px, py = to_pix(ra0, de0); px, py = float(px), float(py); out.update(pred_pix=[px, py], edge_px=[px + hd['RV_X0'], py + hd['RV_Y0'], hd['RV_NX'], hd['RV_NY']])
    if not (15 < px < a.shape[1] - 15 and 15 < py < a.shape[0] - 15): out['fail'] = 'place too near the edge of the cut'; return out
    Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
    def best(r):
        m = (X - px) ** 2 + (Y - py) ** 2 <= (r / sc) ** 2; i = np.argmax(np.where(m, SN, -99)); return float(SN.flat[i]), int(X.flat[i]), int(Y.flat[i])
    s1, x1, y1 = best(rad); s3 = best(3.0)[0]; out.update(sn_at_place=float(SN[int(round(py)), int(round(px))]), sn_1arcsec=s1, sn_3arcsec=s3, bad_near=bool(bad[int(py) - 4:int(py) + 5, int(px) - 4:int(px) + 5].any()))
    # chance: 2000 other places on this cut
    rng = np.random.default_rng(1); k = int(np.ceil(rad / sc)); M = maximum_filter(SN, footprint=(np.hypot(*np.mgrid[-k:k + 1, -k:k + 1]) <= rad / sc))
    xs = rng.integers(30, a.shape[1] - 30, 4000); ys = rng.integers(30, a.shape[0] - 30, 4000); v = M[ys, xs]
    out.update(chance_ge5=float(np.mean(v >= 5)), chance_ge_obs=float(np.mean(v >= s1)))
    if not full: return out
    r = gfit(a, x1, y1)
    if r is not None and s1 >= 3.5:
        ra, de = None, None
        # invert: pixel offset -> sky by local scale
        e = 1e-4; pa = to_pix(ra0 + e / np.cos(np.radians(de0)), de0); pb = to_pix(ra0, de0 + e)
        Jm = np.array([[pa[0] - px, pb[0] - px], [pa[1] - py, pb[1] - py]]) / (e * 3600)   # px per arcsec (east, north)
        dE, dN = np.linalg.solve(Jm, [r[0] - px, r[1] - py])
        out.update(off_east_arcsec=float(dE), off_north_arcsec=float(dN), off_arcsec=float(np.hypot(dE, dN)), ra=ra0 + dE / 3600 / np.cos(np.radians(de0)), dec=de0 + dN / 3600,
                   width_ratio=float(r[2] / sg), pos_err_arcsec=float(sg * sc / max(s1, 1)))
        # zero point from catalogue stars
        try:
            T = tractor(ra0, de0, tag); fl = np.array(T['flux_' + band], 'f8'); ty = np.array([str(t).strip() for t in T['type']])
            m = (ty == 'PSF') & (fl > 0); mag = 22.5 - 2.5 * np.log10(np.where(fl > 0, fl, 1)); m &= (mag > 17.5) & (mag < 21.)
            zx, zy = to_pix(np.array(T['ra'])[m], np.array(T['dec'])[m]); zp = []; m5 = []
            for xx, yy, mm in zip(zx, zy, mag[m]):
                if not (12 < xx < a.shape[1] - 12 and 12 < yy < a.shape[0] - 12): continue
                q = gfit(a, xx, yy, sig=sg)
                if q is None or q[3] <= 0 or np.hypot(q[0] - xx, q[1] - yy) > 1.5: continue
                zp.append(mm + 2.5 * np.log10(q[3])); m5.append(mm + 2.5 * np.log10(max(SN[int(round(q[1])), int(round(q[0]))], 1) / 5))
            q = gfit(a, r[0], r[1], sig=sg)
            out.update(mag=float(np.median(zp) - 2.5 * np.log10(q[3])), zp_scatter=float(1.4826 * np.median(abs(np.array(zp) - np.median(zp)))), n_zp=len(zp), depth5=float(np.median(m5)))
            d = np.hypot((np.array(T['ra']) - out['ra']) * np.cos(np.radians(de0)), np.array(T['dec']) - out['dec']) * 3600; i = np.argmin(d)
            out.update(nearest_catalogue_arcsec=float(d[i]), nearest_catalogue_type=ty[i], nearest_catalogue_mag={b: float(22.5 - 2.5 * np.log10(max(float(T['flux_' + b][i]), 1e-3))) for b in 'grz'})
        except Exception as e: out['zp_fail'] = repr(e)[:100]
    else:
        try:
            T = tractor(ra0, de0, tag); fl = np.array(T['flux_' + band], 'f8'); ty = np.array([str(t).strip() for t in T['type']])
            m = (ty == 'PSF') & (fl > 0); mag = 22.5 - 2.5 * np.log10(np.where(fl > 0, fl, 1)); m &= (mag > 17.5) & (mag < 21.)
            zx, zy = to_pix(np.array(T['ra'])[m], np.array(T['dec'])[m]); m5 = []
            for xx, yy, mm in zip(zx, zy, mag[m]):
                if not (12 < xx < a.shape[1] - 12 and 12 < yy < a.shape[0] - 12): continue
                v = SN[int(round(yy)) - 2:int(round(yy)) + 3, int(round(xx)) - 2:int(round(xx)) + 3].max()
                if v > 8: m5.append(mm + 2.5 * np.log10(v / 5))
            out.update(depth5=float(np.median(m5)), n_zp=len(m5))
        except Exception as e: out['zp_fail'] = repr(e)[:100]
    # stamp for the picture
    xi, yi = int(round(px)), int(round(py))
    if stamp: np.save(W + f"stamp_{stamp}.npy", SN[yi - 20:yi + 21, xi - 20:xi + 21])
    return out
if __name__ == '__main__':
    P = json.load(open('/home/user/work/fu_review2/pred.json')); R = {}
    for n, p in P.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        f = glob.glob(W + n + '_*.fits')
        if not f: continue
        try: r = measure(f[0], p['ra'], p['dec'], p['band'], n)
        except Exception as e: r = dict(fail=repr(e)[:200])
        R[n] = r; print(time.strftime('%H:%M:%S', time.gmtime()), n, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    json.dump(R, open('/home/user/work/fu_review2/measured.json', 'w'), indent=1)
