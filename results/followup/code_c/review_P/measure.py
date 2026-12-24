"""Reviewer's blind measurement. Uses only predicted places (pred.json). One process, small memory."""
import json, sys, os, io, time, gzip, gc, numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, maximum_filter
import warnings; warnings.filterwarnings('ignore')
W = '/home/user/work/fu_review/'
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
def get(url, timeout=120, **kw):
    for k in range(4):
        try:
            r = S.get(url, timeout=timeout, **kw)
            if r.status_code == 200: return r
            print('  http', r.status_code, url[:90], flush=True)
            if r.status_code == 404: return None
        except Exception as e: print('  err', repr(e)[:80], flush=True)
        time.sleep(5 * (k + 1))
    return None
def image(chip):
    fn = W + 'img/' + chip + '.fits'
    if not os.path.exists(fn):
        for layer in ('ls-dr10', 'ls-dr11', 'ls-dr9'):
            r = get(f'https://www.legacysurvey.org/viewer/image-data/{layer}/{chip}')
            if r is not None and len(r.content) > 1e6:
                b = r.content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
                open(fn, 'wb').write(b); break
        else: return None
    f = fits.open(fn); return f
def gaia(x):
    fn = W + 'gaia_' + x.get('tag', '') + x['chip'] + '.csv'
    if not os.path.exists(fn):
        c = np.cos(np.radians(x['dec_pred'])); h = 0.12
        q = ("select source_id,ra,dec,pmra,pmdec,phot_g_mean_mag from gaiadr3.gaia_source where ra between %.5f and %.5f "
             "and dec between %.5f and %.5f and phot_g_mean_mag between 15.5 and 20.7" % (x['ra_pred'] - h / c, x['ra_pred'] + h / c, x['dec_pred'] - h, x['dec_pred'] + h))
        for k in range(4):
            try:
                r = S.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=90)
                if r.status_code == 200 and r.text.startswith('source_id'): open(fn, 'w').write(r.text); break
            except Exception as e: print('  gaia err', repr(e)[:80])
            time.sleep(5)
    g = np.genfromtxt(fn, delimiter=',', names=True)
    return g
def lscat(x):
    fn = W + 'ls_' + x.get('tag', '') + x['chip'] + '.fits'
    if not os.path.exists(fn):
        c = np.cos(np.radians(x['dec_pred'])); h = 0.05
        r = get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits?ralo=%.5f&rahi=%.5f&declo=%.5f&dechi=%.5f' % (x['ra_pred'] - h / c, x['ra_pred'] + h / c, x['dec_pred'] - h, x['dec_pred'] + h))
        if r is None: return None
        open(fn, 'wb').write(r.content)
    try: return fits.open(fn)[1].data
    except Exception: return None
def gfit(a, x0, y0, sig=None, half=8, s0=1.8):
    """circular Gaussian fit near (x0,y0), 0-based pixel. returns x,y,sigma,amp,ok"""
    ix, iy = int(round(x0)), int(round(y0))
    if ix < half + 1 or iy < half + 1 or ix >= a.shape[1] - half - 1 or iy >= a.shape[0] - half - 1: return None
    st = a[iy - half:iy + half + 1, ix - half:ix + half + 1].astype('f8')
    if not np.all(np.isfinite(st)) or np.any(st == 0): return None
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]
    bg = np.median(np.r_[st[0], st[-1], st[:, 0], st[:, -1]])
    def mod(p):
        s = p[3] if sig is None else sig
        return p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / (2 * s * s)) + p[4 if sig is None else 3]
    p0 = [st[half - 1:half + 2, half - 1:half + 2].max() - bg, x0 - ix, y0 - iy] + ([s0] if sig is None else []) + [bg]
    lo = [-np.inf, -half, -half] + ([0.4] if sig is None else []) + [-np.inf]; hi = [np.inf, half, half] + ([8] if sig is None else []) + [np.inf]
    try: r = least_squares(lambda p: (mod(p) - st).ravel(), p0, bounds=(lo, hi))
    except Exception: return None
    p = r.x; s = p[3] if sig is None else sig
    return ix + p[1], iy + p[2], s, p[0], r.success
def run(x):
    out = dict(image=x['image'], chip=x['chip'], band=x['band'], mjd_list=x['mjd'], ra_pred=x['ra_pred'], dec_pred=x['dec_pred'])
    f = image(x['chip'])
    if f is None: out['fail'] = 'no image'; return out
    h0, h1 = f[0].header, f[-1].header; a = np.array(f[-1].data, 'f4'); f.close()
    mid = h0['MJD-OBS'] + h0['EXPTIME'] / 172800.
    out.update(mjd_header_mid=mid, exptime=h0['EXPTIME'], dt_s=(mid - x['mjd']) * 86400, dateobs=str(h0.get('DATE-OBS')), filt=str(h0.get('FILTER'))[:1], expnum=h0.get('EXPNUM'), timesys=str(h0.get('TIMESYS')))
    w = WCS(h1); yr = 2000 + (mid - 51544.5) / 365.25
    g = gaia(x); g = g[np.isfinite(g['pmra'])]
    c = np.cos(np.radians(g['dec'])); gra = g['ra'] + g['pmra'] * (yr - 2016.0) / 3.6e6 / c; gde = g['dec'] + g['pmdec'] * (yr - 2016.0) / 3.6e6
    px, py = w.all_world2pix(gra, gde, 0, quiet=True)
    tx, ty = w.all_world2pix(x['ra_pred'], x['dec_pred'], 0, quiet=True); tx, ty = float(tx), float(ty)
    out.update(x_wcs=tx, y_wcs=ty, nx=a.shape[1], ny=a.shape[0])
    if not (20 < tx < a.shape[1] - 20 and 20 < ty < a.shape[0] - 20): out['fail'] = 'prediction off chip or at edge'; return out
    st = []
    for i in range(len(g)):
        if np.hypot(px[i] - tx, py[i] - ty) > 1500: continue
        r = gfit(a, px[i], py[i])
        if r and r[4] and r[3] > 0 and np.hypot(r[0] - px[i], r[1] - py[i]) < 6 and 0.6 < r[2] < 5: st.append((px[i], py[i], r[0] - px[i], r[1] - py[i], r[2], g['phot_g_mean_mag'][i]))
    st = np.array(st); out['n_gaia_fit'] = len(st)
    if len(st) < 5: out['fail'] = 'too few Gaia stars'; return out
    # keep unsaturated: width near the mode
    sg = np.median(st[:, 4]); st = st[np.abs(st[:, 4] - sg) < 0.25 * sg]; sg = float(np.median(st[:, 4]))
    A = np.c_[np.ones(len(st)), st[:, 0] - tx, st[:, 1] - ty]; ok = np.ones(len(st), bool)
    for _ in range(4):
        cx = np.linalg.lstsq(A[ok], st[ok, 2], rcond=None)[0]; cy = np.linalg.lstsq(A[ok], st[ok, 3], rcond=None)[0]
        rs = np.hypot(st[:, 2] - A @ cx, st[:, 3] - A @ cy); ok = rs < max(3 * np.median(rs[ok]), 0.3)
    scale = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    out.update(n_gaia_used=int(ok.sum()), wcs_shift_px=[float(cx[0]), float(cy[0])], gaia_rms_arcsec=float(np.sqrt(np.mean(rs[ok]**2)) * scale / np.sqrt(2)), star_fwhm_arcsec=sg * 2.3548 * scale, pixscale=scale,
               err_at_target_arcsec=float(np.sqrt(np.mean(rs[ok]**2)) * scale / np.sqrt(2) / np.sqrt(ok.sum()) * 1.7))
    ex, ey = tx + cx[0], ty + cy[0]            # expected pixel on the detector, Gaia frame
    # matched filter map on a 301 px cutout
    H = 150; ix, iy = int(round(ex)), int(round(ey)); x0, x1, y0, y1 = max(ix - H, 0), min(ix + H + 1, a.shape[1]), max(iy - H, 0), min(iy + H + 1, a.shape[0])
    cu = a[y0:y1, x0:x1].astype('f8'); bad = ~np.isfinite(cu) | (cu == 0); med = np.median(cu[~bad]); cu = np.where(bad, 0, cu - med)
    m = gaussian_filter(cu, sg); v = m[~gaussian_filter(bad.astype('f8'), sg).astype(bool) if False else ~bad]
    mad = 1.4826 * np.median(np.abs(v - np.median(v))); sn = (m - np.median(v)) / mad
    R = 2.0 / scale                                   # search radius 2 arcsec, fixed before any look
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - ex, yy - ey); k = d <= R
    j = np.argmax(np.where(k, sn, -9)); pk = float(sn.flat[j]); pxk, pyk = float(xx.flat[j]), float(yy.flat[j])
    rr = int(np.ceil(R)); fy, fx = np.mgrid[-rr:rr + 1, -rr:rr + 1]; mf = maximum_filter(sn, footprint=np.hypot(fx, fy) <= R)
    far = d > 4 * R
    out.update(peak_sn=pk, chance_frac=float(np.mean(mf[far] >= pk)), bad_near=int(bad[k].sum()), sky_rms_pix=float(1.4826 * np.median(np.abs(cu[~bad]))))
    np.save(W + 'stamp_' + x.get('tag', '') + x['chip'] + '.npy', a[iy - 30:iy + 31, ix - 30:ix + 31]) if (iy > 30 and ix > 30) else None
    r = gfit(a, pxk, pyk, s0=sg); r2 = gfit(a, pxk, pyk, sig=sg)
    if r is None or r2 is None: out['fail'] = 'fit failed at peak'; return out
    mx, my = r2[0], r2[1]                             # fixed-width fit gives the position
    dx = np.array([1, mx - tx, my - ty]); ra, de = w.all_pix2world(mx - dx @ cx, my - dx @ cy, 0)
    cd = np.cos(np.radians(x['dec_pred']))
    out.update(x=mx, y=my, ra=float(ra), dec=float(de), d_ra_arcsec=float((ra - x['ra_pred']) * cd * 3600), d_dec_arcsec=float((de - x['dec_pred']) * 3600),
               fwhm_arcsec=float(r[2] * 2.3548 * scale), width_ratio=float(r[2] / sg), amp=float(r2[3]))
    flux = r2[3] * 2 * np.pi * sg * sg
    # centroid error ~ fwhm / (2.35 * sn) per axis, plus frame error
    out['pos_err_arcsec'] = float(np.hypot(sg * scale / max(pk, 1), out['err_at_target_arcsec']))
    # zero point and neighbours from the Legacy Surveys DR10 catalogue
    L = lscat(x)
    if L is not None and len(L):
        b = out['filt']; zp = []
        if 'flux_' + b in L.columns.names:
            fl = L['flux_' + b]; sel = (L['type'] == 'PSF') & (fl > 3) & (fl < 250) & (L['fracflux_' + b] < 0.05)
            lx, ly = w.all_world2pix(L['ra'][sel], L['dec'][sel], 0, quiet=True)
            for i in range(sel.sum()):
                q = gfit(a, lx[i] + cx[0], ly[i] + cy[0], sig=sg)
                if q and q[4] and q[3] > 0 and np.hypot(q[0] - lx[i] - cx[0], q[1] - ly[i] - cy[0]) < 2: zp.append(22.5 - 2.5 * np.log10(fl[sel][i]) + 2.5 * np.log10(q[3] * 2 * np.pi * sg * sg))
            if len(zp) >= 3:
                zp = np.array(zp); z = np.median(zp); out.update(zp=float(z), zp_n=len(zp), zp_scatter=float(1.4826 * np.median(np.abs(zp - z))))
                if flux > 0: out['mag'] = float(z - 2.5 * np.log10(flux)); out['mag_err'] = float(1.0857 / max(pk, 1))
                out['lim5'] = float(z - 2.5 * np.log10(5 * mad * 4 * np.pi * sg * sg))   # 5 sigma point source, matched filter
        dd = np.hypot((L['ra'] - ra) * cd, L['dec'] - de) * 3600; o = np.argsort(dd)[:2]
        out['ls_near'] = [dict(sep=float(dd[i]), type=str(L['type'][i]).strip(), mjd_min=float(L['mjd_min'][i]), mjd_max=float(L['mjd_max'][i]),
                               mags=[float(22.5 - 2.5 * np.log10(max(L['flux_' + q][i], 1e-3))) for q in 'griz'], nobs=[int(L['nobs_' + q][i]) for q in 'griz']) for i in o]
    out['frame'] = dict(cx=[float(v) for v in cx], cy=[float(v) for v in cy], tx=tx, ty=ty, sg=sg)
    del a; gc.collect(); return out
if __name__ == '__main__':
    P = json.load(open(W + 'pred.json'))['images']; res = []
    fn = W + 'meas.json'
    done = {r['chip']: r for r in json.load(open(fn))} if os.path.exists(fn) else {}
    for x in P:
        if x['chip'] in done and 'fail' not in done[x['chip']]: res.append(done[x['chip']]); continue
        t = time.time()
        try: r = run(x)
        except Exception as e: r = dict(image=x['image'], chip=x['chip'], fail=repr(e)[:200])
        res.append(r); json.dump(res, open(fn, 'w'), indent=0)
        print(time.strftime('%H:%M:%S', time.gmtime()), x['image'], x['chip'], x['band'], 'dt %.1fs' % r.get('dt_s', np.nan), r.get('fail', ''), 'SN %.1f chance %.4f off %.2f %.2f w %.2f mag %.2f fwhm* %.2f rms %.3f n %d' % tuple(r.get(k, np.nan) for k in ('peak_sn', 'chance_frac', 'd_ra_arcsec', 'd_dec_arcsec', 'width_ratio', 'mag', 'star_fwhm_arcsec', 'gaia_rms_arcsec', 'n_gaia_used')), '%.0fs' % (time.time() - t), flush=True)
