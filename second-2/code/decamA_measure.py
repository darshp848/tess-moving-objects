"""Blind measurement of DECam places (lead part of session second-2). Own star-shape fit and own Gaia tie.
Usage: python3 decamA_measure.py DATADIR OUT.json
Decisions written here before any pixel was looked at (25 Dec 2026, about 01:52 UTC):
- Star shape: elliptical Moffat, shape = median over fits to Gaia stars of the same chip.
- S/N = fitted flux / (local sky scatter / sqrt(sum P^2)). Sky scatter from 64 px blocks (MAD).
- Chance of a false peak, two numbers: (a) 1000 random places on the chip, highest matched-filter S/N within
  3 arcsec as high as at the place (real sky sources are not removed, so this is an upper number);
  (b) the same on the sign-flipped map (noise only).
- Rule 4: other-night single DECam exposures, measured the same way; S/N >= 3.5 within 1 arcsec fails.
  The Legacy Surveys DR10 catalog is looked up too ("catalog only"). A stack that contains the measured
  exposure cannot fail a place alone, since the source itself is in it; such a match is a named doubt.
- Time: DATE-OBS (primary header, start, UTC) + EXPTIME/2.
"""
import sys, os, json, io, csv, time, numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time, TimeDelta
from scipy.optimize import least_squares
from scipy.ndimage import zoom, median_filter, maximum_filter
from scipy.signal import fftconvolve
import warnings; warnings.filterwarnings('ignore')
D = sys.argv[1] + '/'; UA = {'User-Agent': 'python-astro-client/1.0'}; PIX = 0.2626; RAD = 3.0
rng = np.random.default_rng(20261225)

def get(u, f, post=None, **p):
    if os.path.exists(f) and os.path.getsize(f) > 0: return open(f, 'rb').read()
    for k in range(3):
        try:
            r = requests.post(u, data=post, headers=UA, timeout=(15, 120)) if post else requests.get(u, params=p, headers=UA, timeout=(15, 120))
            if r.status_code == 200: open(f, 'wb').write(r.content); return r.content
            if r.status_code in (403, 404): break
        except Exception as e: pass
        time.sleep(4 + 6 * k)
    return None

def gaia(ra, dec, tag, rad=0.17):
    q = f"SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra:.4f},{dec:.4f},{rad}))"
    r = get('https://gea.esac.esa.int/tap-server/tap/sync', D + f'gaia_{tag}.csv', post=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, MAXREC=100000))
    L = list(csv.DictReader(io.StringIO(r.decode()))); f = lambda k: np.array([float(x[k]) if x[k] not in ('', 'null') else np.nan for x in L])
    return dict(ra=f('ra'), dec=f('dec'), pmra=f('pmra'), pmdec=f('pmdec'), g=f('phot_g_mean_mag'))

def ps1(ra, dec, tag, rad=0.17):
    r = get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', D + f'ps1_{tag}.csv', ra=ra, dec=dec, radius=rad, **{'nDetections.gte': 6, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag]', 'pagesize': 50000})
    if not r: return None
    L = list(csv.DictReader(io.StringIO(r.decode()))); f = lambda k: np.array([float(x[k]) if x[k] not in ('', 'null') else np.nan for x in L])
    return {k: f(k) for k in ('raMean', 'decMean', 'gMeanPSFMag', 'rMeanPSFMag', 'iMeanPSFMag', 'zMeanPSFMag')}

def moffat(p, yy, xx):
    x0, y0, F, a, q, th, be = p; c, s = np.cos(th), np.sin(th); dx, dy = xx - x0, yy - y0
    u = (dx * c + dy * s) / a; v = (-dx * s + dy * c) / (a * q)
    return F * (be - 1) / (np.pi * a * a * q) * (1 + u * u + v * v) ** (-be)

def blocks(img, B=64):
    ny, nx = img.shape; Ny, Nx = -(-ny // B), -(-nx // B); P = np.full((Ny * B, Nx * B), np.nan, 'f4'); P[:ny, :nx] = img
    R = P.reshape(Ny, B, Nx, B).transpose(0, 2, 1, 3).reshape(Ny, Nx, B * B)
    med = np.nanmedian(R, 2); mad = np.nanmedian(np.abs(R - med[:, :, None]), 2) * 1.4826
    med = median_filter(np.nan_to_num(med, nan=np.nanmedian(med)), 3); mad = median_filter(np.nan_to_num(mad, nan=np.nanmedian(mad)), 3)
    up = lambda g: zoom(g, B, order=1)[:ny, :nx]
    return up(med), up(mad)

class Chip:
    def __init__(s, layer, exp, ccd, full=True):
        s.name = f'{exp}-{ccd}'; pre = D + f'{layer}_{exp}_{ccd}_'
        h = fits.open(pre + 'image.fits'); s.h0, s.h1 = h[0].header, h[1].header; img = h[1].data.astype('f4')
        s.dq = fits.open(pre + 'dq.fits')[1].data if os.path.exists(pre + 'dq.fits') else np.zeros(img.shape, 'i4')
        s.w = WCS(s.h1); s.ny, s.nx = img.shape; s.band = s.h0['FILTER'].split()[0]; s.exptime = float(s.h0['EXPTIME'])
        s.t0 = Time(s.h0['DATE-OBS'], scale='utc'); s.tmid = s.t0 + TimeDelta(s.exptime / 2, format='sec')
        s.mjd_check = abs(s.t0.mjd - float(s.h0['MJD-OBS'])) * 86400
        bad = (s.dq > 0) | ~np.isfinite(img); img[bad] = np.nan
        bg, s.sig = blocks(img); s.img = np.nan_to_num(img - bg, nan=0.0); s.bad = bad
        s.sat = float(s.h1.get('SATURATE', 40000)); s.stars()
    def stars(s):
        rc, dc = s.w.all_pix2world(s.nx / 2, s.ny / 2, 0); s.rc, s.dc = float(rc), float(dc)
        tag = f'{s.rc:.2f}_{s.dc:.2f}'; G = gaia(s.rc, s.dc, tag); s.G = G; yr = s.tmid.jyear - 2016.0
        ra = G['ra'] + np.nan_to_num(G['pmra']) * yr / 3.6e6 / np.cos(np.radians(G['dec'])); de = G['dec'] + np.nan_to_num(G['pmdec']) * yr / 3.6e6
        s.gra, s.gde = ra, de; x, y = s.w.all_world2pix(ra, de, 0); s.gx, s.gy = x, y
        ok = (x > 25) & (x < s.nx - 25) & (y > 25) & (y < s.ny - 25) & np.isfinite(G['pmra']) & (G['g'] > 16.5) & (G['g'] < 20.7)
        fw0 = float(s.h1.get('FWHM', 5.0)); H = int(max(8, round(2.2 * fw0))); yy, xx = np.mgrid[-H:H + 1, -H:H + 1].astype(float); R = []
        for i in np.where(ok)[0]:
            ix, iy = int(round(x[i])), int(round(y[i])); st = s.img[iy - H:iy + H + 1, ix - H:ix + H + 1]
            if s.bad[iy - H:iy + H + 1, ix - H:ix + H + 1].any() or st.max() + 1500 > 0.6 * s.sat: continue
            F0 = st.sum()
            if F0 < 30 * s.sig[iy, ix] * fw0: continue
            a0 = fw0 / 2 / np.sqrt(2 ** (1 / 3.) - 1)
            try: r = least_squares(lambda p: (moffat(p, yy, xx) - st).ravel(), [0, 0, F0, a0, 0.95, 0.3, 3.0], bounds=([-4, -4, 0, 0.5, 0.3, -4, 1.5], [4, 4, 1e9, 30, 1.0, 4, 8]))
            except Exception: continue
            R.append([i, ix + r.x[0], iy + r.x[1]] + list(r.x[2:]) + [np.sqrt(np.mean(r.fun ** 2)) / s.sig[iy, ix]])
        R = np.array(R); s.nstar_shape = len(R)
        be = np.median(R[:, 7]); fw = 2 * R[:, 4] * np.sqrt(2 ** (1 / R[:, 7]) - 1) * np.sqrt(R[:, 5]); gd = np.abs(fw - np.median(fw)) < 0.15 * np.median(fw)
        # shape: median of well-fitted stars; angle through the median of cos/sin of twice the angle
        a = np.median(R[gd, 4]); q = np.median(R[gd, 5]); th = 0.5 * np.arctan2(np.median(np.sin(2 * R[gd, 6])), np.median(np.cos(2 * R[gd, 6])))
        s.shape = (a, q, th, be); s.fwhm = 2 * a * np.sqrt(2 ** (1 / be) - 1) * np.sqrt(q); s.fw_scatter = float(np.std(fw[gd]) / np.median(fw[gd]))
        s.H = int(max(8, round(2.0 * s.fwhm))); H = s.H; s.yy, s.xx = np.mgrid[-H:H + 1, -H:H + 1].astype(float)
        s.K = moffat([0, 0, 1, a, q, th, be], s.yy, s.xx); s.K2 = (s.K ** 2).sum()
        S = []
        for i, x0, y0 in R[gd][:, :3]:
            f = s.fit(x0, y0, free_w=False)
            if f: S.append([int(i), f['x'], f['y'], f['flux'], f['snr']])
        s.S = np.array(S); s.tie()
        s.snr = fftconvolve(s.img, s.K[::-1, ::-1], mode='same') / (s.sig * np.sqrt(s.K2))
    def fit(s, x0, y0, free_w=True, img=None, lim=None):
        img = s.img if img is None else img; ix, iy = int(round(x0)), int(round(y0)); H = s.H
        if ix < H or iy < H or ix >= s.nx - H or iy >= s.ny - H: return None
        st = img[iy - H:iy + H + 1, ix - H:ix + H + 1]; a, q, th, be = s.shape; sg = s.sig[iy, ix]; lim = lim or H / 2
        m = lambda p: moffat([p[0], p[1], p[2], a * p[3], q, th, be], s.yy, s.xx)
        F0 = max((st * s.K).sum() / s.K2, sg)
        r = least_squares(lambda p: (m([p[0], p[1], p[2], 1.0]) - st).ravel(), [x0 - ix, y0 - iy, F0], bounds=([x0 - ix - lim, y0 - iy - lim, -1e9], [x0 - ix + lim, y0 - iy + lim, 1e9]))
        P = m([r.x[0], r.x[1], 1.0, 1.0]); err = sg / np.sqrt((P ** 2).sum()); res = (st - r.x[2] * P)
        o = dict(x=ix + r.x[0], y=iy + r.x[1], flux=r.x[2], snr=r.x[2] / err, maxres_sigma=float(res.max() / sg), width=None)
        if free_w and r.x[2] > 0:
            r2 = least_squares(lambda p: (m(p) - st).ravel(), list(r.x) + [1.0], bounds=([r.x[0] - 2, r.x[1] - 2, 0, 0.2], [r.x[0] + 2, r.x[1] + 2, 1e9, 5]))
            o['width'] = float(r2.x[3])
        return o
    def tan(s, ra, de):
        r, d, r0, d0 = np.radians(ra), np.radians(de), np.radians(s.rc), np.radians(s.dc); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(r - r0)
        return np.degrees(np.cos(d) * np.sin(r - r0) / c) * 3600, np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(r - r0)) / c) * 3600
    def untan(s, xi, eta):
        x, y, r0, d0 = np.radians(xi / 3600), np.radians(eta / 3600), np.radians(s.rc), np.radians(s.dc); den = np.cos(d0) - y * np.sin(d0)
        return np.degrees(r0 + np.arctan2(x, den)) % 360, np.degrees(np.arctan2(np.sin(d0) + y * np.cos(d0), np.hypot(x, den)))
    def basis(s, x, y, n):
        u, v = (np.atleast_1d(x) - s.nx / 2) / 1000., (np.atleast_1d(y) - s.ny / 2) / 1000.
        return np.array([u ** i * v ** (k - i) for k in range(n + 1) for i in range(k + 1)]).T
    def tie(s):
        S = s.S[s.S[:, 4] > 20]; i = S[:, 0].astype(int); xi, eta = s.tan(s.gra[i], s.gde[i]); x, y = S[:, 1], S[:, 2]; best = None
        A = s.basis(x, y, 1); keep = np.ones(len(x), bool)
        for it in range(2):
            cx = np.linalg.lstsq(A[keep], xi[keep], rcond=None)[0]; ce = np.linalg.lstsq(A[keep], eta[keep], rcond=None)[0]
            d = np.hypot(xi - A @ cx, eta - A @ ce); keep = d < max(0.15, 4 * 1.4826 * np.median(d[keep]))
        for n in (1, 2, 3):
            A = s.basis(x[keep], y[keep], n)
            if A.shape[0] < 2 * A.shape[1]: continue
            Hh = A @ np.linalg.pinv(A); h = np.clip(np.diag(Hh), 0, 0.9); cx = np.linalg.lstsq(A, xi[keep], rcond=None)[0]; ce = np.linalg.lstsq(A, eta[keep], rcond=None)[0]
            lx, le = (xi[keep] - A @ cx) / (1 - h), (eta[keep] - A @ ce) / (1 - h); loo = np.sqrt(np.mean(lx ** 2 + le ** 2) / 2)
            if best is None or loo < best['loo']: best = dict(n=n, cx=cx, ce=ce, loo=float(loo), N=int(keep.sum()), cov=np.linalg.inv(A.T @ A), rx=float(np.std(xi[keep] - A @ cx)), re=float(np.std(eta[keep] - A @ ce)))
        s.T = best
        # header WCS against Gaia, for comparison
        r, d = s.w.all_pix2world(x[keep], y[keep], 0); hx, he = s.tan(r, d); s.hdr_vs_gaia = (float(np.median(hx - xi[keep])), float(np.median(he - eta[keep])), float(np.std(hx - xi[keep])), float(np.std(he - eta[keep])))
    def sky(s, x, y):
        b = s.basis(x, y, s.T['n']); xi, eta = b @ s.T['cx'], b @ s.T['ce']; r, d = s.untan(xi, eta)
        te = np.sqrt(np.einsum('ij,jk,ik->i', b, s.T['cov'], b)); return r, d, te * s.T['rx'], te * s.T['re']
    def pix(s, ra, de):
        x, y = s.w.all_world2pix(ra, de, 0); x, y = float(x), float(y)
        for it in range(4):  # invert own tie by Newton steps from the header solution
            r, d, _, _ = s.sky(x, y); dxi, deta = s.tan(ra, de)[0] - s.tan(r[0], d[0])[0], s.tan(ra, de)[1] - s.tan(r[0], d[0])[1]
            e = 1.0; r1, d1, _, _ = s.sky(x + e, y); r2, d2, _, _ = s.sky(x, y + e)
            J = np.array([[s.tan(r1[0], d1[0])[0] - s.tan(r[0], d[0])[0], s.tan(r2[0], d2[0])[0] - s.tan(r[0], d[0])[0]], [s.tan(r1[0], d1[0])[1] - s.tan(r[0], d[0])[1], s.tan(r2[0], d2[0])[1] - s.tan(r[0], d[0])[1]]])
            dx, dy = np.linalg.solve(J, [dxi, deta]); x += dx; y += dy
        s.J = J; return x, y
    def zp(s):
        P = ps1(s.rc, s.dc, f'{s.rc:.2f}_{s.dc:.2f}'); band = {'VR': 'r', 'Y': 'z', 'u': 'g'}.get(s.band, s.band)
        hz = s.h0.get('MAGZERO'); out = dict(header_MAGZERO=hz, ps1_band=band, zp=None, n=0)
        if P is not None and len(P['raMean']):
            i = s.S[:, 0].astype(int); m = []
            for k, j in enumerate(i):
                d = np.hypot((P['raMean'] - s.G['ra'][j]) * np.cos(np.radians(s.dc)), P['decMean'] - s.G['dec'][j]) * 3600; a = d.argmin()
                mg = P[band + 'MeanPSFMag'][a]
                if d[a] < 0.6 and 16.5 < mg < 21 and s.S[k, 3] > 0: m.append(mg + 2.5 * np.log10(s.S[k, 3]))
            if len(m) >= 5: out.update(zp=float(np.median(m)), n=len(m), zp_scatter=float(1.4826 * np.median(np.abs(np.array(m) - np.median(m)))))
        if out['zp'] is None and hz: out['zp'] = float(hz); out['note'] = 'header MAGZERO used'
        s.Z = out; return out
    def disk(s, r_as):
        r = r_as / PIX; n = int(np.ceil(r)); yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; return (xx ** 2 + yy ** 2) <= r * r
    def peaks(s, x0, y0, r_as, thr=3.0):
        r = r_as / PIX; n = int(np.ceil(r)) + 2; ix, iy = int(round(x0)), int(round(y0))
        if ix < n + 3 or iy < n + 3 or ix >= s.nx - n - 3 or iy >= s.ny - n - 3: return None, []
        sub = s.snr[iy - n:iy + n + 1, ix - n:ix + n + 1]; yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; ins = ((xx + ix - x0) ** 2 + (yy + iy - y0) ** 2) <= r * r
        mx = maximum_filter(sub, 3); P = [(sub[j, i], ix + xx[j, i], iy + yy[j, i]) for j, i in zip(*np.where(ins & (sub == mx) & (sub >= thr)))]
        return float(sub[ins].max()), sorted(P, reverse=True)

def false_peak(c, stat, n=1000):
    fp = c.disk(RAD); xs = rng.integers(40, c.nx - 40, n); ys = rng.integers(40, c.ny - 40, n); k = fp.shape[0] // 2; pos, neg = [], []
    for x, y in zip(xs, ys):
        sub = c.snr[y - k:y + k + 1, x - k:x + k + 1]
        if c.bad[y - k:y + k + 1, x - k:x + k + 1].mean() > 0.05: continue
        pos.append(sub[fp].max()); neg.append((-sub[fp]).max())
    pos, neg = np.array(pos), np.array(neg); return float((pos >= stat).mean()), float((neg >= stat).mean()), len(pos), float(np.median(pos)), float(np.percentile(neg, 95))

def plant(c, flux, n=80):
    """copies of the star shape with the same flux at clean places; fitted the same way"""
    out = []; a, q, th, be = c.shape; tries = 0; fp = c.disk(RAD); k = fp.shape[0] // 2
    while len(out) < n and tries < 2000:
        tries += 1; x, y = rng.uniform(60, c.nx - 60), rng.uniform(60, c.ny - 60); ix, iy = int(round(x)), int(round(y)); H = c.H
        if c.bad[iy - H:iy + H + 1, ix - H:ix + H + 1].any() or c.snr[iy - k:iy + k + 1, ix - k:ix + k + 1][fp].max() > 3.0: continue
        img = c.img[iy - 2 * H:iy + 2 * H + 1, ix - 2 * H:ix + 2 * H + 1].copy(); yy, xx = np.mgrid[-2 * H:2 * H + 1, -2 * H:2 * H + 1].astype(float)
        img += moffat([x - ix, y - iy, flux, a, q, th, be], yy, xx)
        st = img[H:3 * H + 1, H:3 * H + 1]; K = c.K; cc = fftconvolve(img, K[::-1, ::-1], mode='same'); j, i = np.unravel_index(cc[H:3 * H + 1, H:3 * H + 1].argmax(), (2 * H + 1, 2 * H + 1))
        class T: pass
        t = Chip.__new__(Chip); t.__dict__.update(c.__dict__); t.img = img; t.sig = np.full(img.shape, c.sig[iy, ix], 'f4'); t.nx = t.ny = 4 * H + 1
        f = t.fit(i + H, j + H, free_w=True)
        if f: out.append([f['x'] - 2 * H - (x - ix), f['y'] - 2 * H - (y - iy), f['width'] or np.nan, f['snr']])
    return np.array(out)

def measure(place, c, others, cat_fn):
    o = dict(id=place['id'], image=place['image'], band=c.band, exptime_s=c.exptime, utc_mid=c.tmid.isot[:21], time_fields='primary header DATE-OBS (start, UTC; agrees with MJD-OBS to %.2f s) + EXPTIME/2' % c.mjd_check,
             fwhm_arcsec=round(c.fwhm * PIX, 3), gaia_tie=dict(n_stars=c.T['N'], order=c.T['n'], loo_rms_arcsec=round(c.T['loo'], 4), header_minus_gaia_arcsec=[round(v, 3) for v in c.hdr_vs_gaia]), rule_fails=[], doubts=[], sources=[], other_nights=[])
    x0, y0 = c.pix(place['ra_deg'], place['dec_deg']); o['pixel'] = [round(x0, 1), round(y0, 1)]
    ZP = c.Z['zp']; ix, iy = int(round(x0)), int(round(y0))
    if not (10 <= x0 < c.nx - 10 and 10 <= y0 < c.ny - 10):
        o.update(label='not usable', doubts=['place is off the chip or within 10 pixels of its edge']); return o
    lim = ZP - 2.5 * np.log10(5 * c.sig[iy, ix] / np.sqrt(c.K2)) if ZP else None; o['limit_5sigma_mag'] = round(float(lim), 2) if lim else None
    stat, P = c.peaks(x0, y0, RAD)
    if stat is None: o.update(label='not usable', doubts=['too near the chip edge for the search radius']); return o
    fa, fb, nb, medpos, neg95 = false_peak(c, stat); o.update(best_matched_filter_snr_in_radius=round(stat, 2), false_peak_chance=round(fa, 4), false_peak_chance_noise_only=round(fb, 4), n_blank=nb)
    r = RAD / PIX; fmask = c.bad[iy - int(r) - 1:iy + int(r) + 2, ix - int(r) - 1:ix + int(r) + 2].mean(); o['masked_fraction_in_radius'] = round(float(fmask), 3)
    if fmask > 0.5: o.update(label='not usable', doubts=['more than half of the search circle is masked']); return o
    for sn0, px, py in P[:4]:
        f = c.fit(px, py, free_w=True, lim=2.0)
        if not f or f['snr'] < 3.5 or np.hypot(f['x'] - x0, f['y'] - y0) * PIX > RAD + 0.3: continue
        ra, de, tx, te = c.sky(f['x'], f['y']); ra, de = float(ra[0]), float(de[0]); fails = []; db = []
        pl = plant(c, f['flux'], 80); J = c.J
        if len(pl) >= 30:
            dxi = pl[:, 0] * J[0, 0] + pl[:, 1] * J[0, 1]; det = pl[:, 0] * J[1, 0] + pl[:, 1] * J[1, 1]; g = np.hypot(dxi, det) < 1.5
            ce_x, ce_y = 1.4826 * np.median(np.abs(dxi[g] - np.median(dxi[g]))), 1.4826 * np.median(np.abs(det[g] - np.median(det[g]))); wl, wh = np.nanpercentile(pl[g, 2], [2.5, 97.5]); cen = 'planted copies (%d)' % g.sum()
        else: ce_x = ce_y = c.fwhm * PIX / (2.35 * f['snr']); wl, wh = 0.7, 1.4; cen = 'FWHM/(2.35 S/N)'
        floor = 0.03 + (0.04 if c.band in ('u', 'g') else 0); ex, ey = np.sqrt(ce_x ** 2 + tx[0] ** 2 + floor ** 2), np.sqrt(ce_y ** 2 + te[0] ** 2 + floor ** 2)
        lo, hi = (min(0.7, wl), max(1.4, wh)) if f['snr'] < 8 else (0.7, 1.4)
        if not (lo <= f['width'] <= hi): fails.append('rule 2: width %.2f of the stars, allowed %.2f to %.2f' % (f['width'], lo, hi))
        dg = np.hypot((c.gra - ra) * np.cos(np.radians(de)), c.gde - de) * 3600
        if dg.min() < 1.5 * c.fwhm * PIX: fails.append('rule 3: Gaia star at %.2f arcsec, G=%.1f' % (dg.min(), c.G['g'][dg.argmin()]))
        jx, jy = int(round(f['x'])), int(round(f['y'])); fw = int(np.ceil(c.fwhm)); yy, xx = np.mgrid[-fw:fw + 1, -fw:fw + 1]; inn = (xx ** 2 + yy ** 2) <= c.fwhm ** 2
        nm = int(c.bad[jy - fw:jy + fw + 1, jx - fw:jx + fw + 1][inn].sum())
        if nm: fails.append('rule 5: %d masked pixels inside 1 FWHM' % nm)
        if min(f['x'], f['y'], c.nx - f['x'], c.ny - f['y']) < 10: fails.append('rule 5: within 10 pixels of the edge')
        if f['maxres_sigma'] > 5: fails.append('rule 5: one pixel %.1f sigma above the fitted star shape' % f['maxres_sigma'])
        mag = ZP - 2.5 * np.log10(f['flux']) if ZP else None
        # rule 4: other nights
        ON = []; deep = 0
        for d in others:
            xo, yo = d.w.all_world2pix(ra, de, 0); xo, yo = float(xo), float(yo)
            if not (30 < xo < d.nx - 30 and 30 < yo < d.ny - 30): continue
            st, _ = d.peaks(xo, yo, 1.0, thr=-99); jx2, jy2 = int(round(xo)), int(round(yo)); l5 = d.Z['zp'] - 2.5 * np.log10(5 * d.sig[jy2, jx2] / np.sqrt(d.K2)) if d.Z['zp'] else None
            mk = float(d.bad[jy2 - 4:jy2 + 5, jx2 - 4:jx2 + 5].mean()); ok = bool(l5 and mag and l5 >= mag and mk < 0.2 and abs((d.tmid - c.tmid).sec) > 72000)
            deep += ok; e = dict(image='DECam %s %s' % (d.name, d.band), date=d.tmid.isot[:10], limit_5sigma_mag=round(float(l5), 2) if l5 else None, best_snr_within_1arcsec=round(st, 2), masked_fraction=round(mk, 2), deep_enough=ok)
            ON.append(e)
            if st >= 3.5 and mk < 0.2 and abs((d.tmid - c.tmid).sec) > 72000: fails.append('rule 4: S/N %.1f within 1 arcsec in DECam %s %s of %s' % (st, d.name, d.band, e['date']))
        cat = cat_fn(ra, de)
        if cat is not None:
            ON.append(dict(image='Legacy Surveys DR10 catalog (catalog only; stack of many nights%s)' % ('; contains the measured exposure' if place.get('in_dr10') else ''), found_within_1arcsec=cat))
            if cat and not place.get('in_dr10'): fails.append('rule 4: Legacy Surveys DR10 catalog source within 1 arcsec: %s' % cat)
            elif cat: db.append('Legacy DR10 catalog has a source within 1 arcsec (%s), but that stack contains this exposure' % cat)
        if deep < 2: db.append('rule 4: only %d other-night single images deep enough for S/N 5 at this brightness (colour between bands not known)' % deep)
        lab = ('seen' if f['snr'] >= 5 else 'weak') if not fails else 'not seen'
        o['sources'].append(dict(label=lab, snr=round(float(f['snr']), 2), ra_deg=round(ra, 7), dec_deg=round(de, 7), err_ra_arcsec=round(float(ex), 3), err_dec_arcsec=round(float(ey), 3), centroid_error_from=cen,
                                 offset_from_given_arcsec=round(float(np.hypot((ra - place['ra_deg']) * np.cos(np.radians(de)), de - place['dec_deg']) * 3600), 2), mag=round(float(mag), 2) if mag else None,
                                 mag_err=round(float(np.hypot(1.0857 / f['snr'], c.Z.get('zp_scatter', 0.1) / np.sqrt(max(c.Z['n'], 1)))), 2), shape='width %.2f of the star shape (allowed %.2f to %.2f)' % (f['width'], lo, hi), pixel=[round(f['x'], 2), round(f['y'], 2)],
                                 other_nights=ON, rule_fails=fails, doubts=db))
    S = o['sources']; good = [q for q in S if q['label'] in ('seen', 'weak')]
    if good: b = max(good, key=lambda q: q['snr'])
    elif S: b = max(S, key=lambda q: q['snr'])
    else: b = None
    if b:
        for k in ('label', 'snr', 'ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec', 'offset_from_given_arcsec', 'mag', 'mag_err', 'shape', 'other_nights', 'rule_fails', 'centroid_error_from'): o[k] = b[k]
        o['doubts'] = b['doubts'] + (['%d sources of S/N >= 3.5 inside 3 arcsec; all are listed' % len(S)] if len(S) > 1 else [])
        if b['label'] == 'not seen': o['doubts'].append('a source is there but fails: ' + '; '.join(b['rule_fails']))
    else:
        o.update(label='not seen', snr=round(stat, 2), ra_deg=None, dec_deg=None, err_ra_arcsec=None, err_dec_arcsec=None, mag=None, shape=None)
        o['doubts'].append('no fitted source of S/N >= 3.5 inside 3 arcsec; snr given is the highest matched-filter value in the circle')
        for d in others:
            xo, yo = d.w.all_world2pix(place['ra_deg'], place['dec_deg'], 0)
            if 30 < xo < d.nx - 30 and 30 < yo < d.ny - 30: o['other_nights'].append(dict(image='DECam %s %s' % (d.name, d.band), date=d.tmid.isot[:10], note='covers the place; not needed, nothing to compare'))
    o['zero_point'] = c.Z; return o

def legacy_cat(ra, de):
    """Legacy Surveys DR10 catalog sources within 1 arcsec; '' if none, None if the lookup failed. (First version asked a wrong address and always gave None; corrected 25 Dec 2026 before any catalog answer was used.)"""
    d = 1.2 / 3600
    try:
        from astropy.table import Table
        r = requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits', params=dict(ralo=ra - d / np.cos(np.radians(de)), rahi=ra + d / np.cos(np.radians(de)), declo=de - d, dechi=de + d), headers=UA, timeout=60)
        if r.status_code == 200 and r.content.startswith(b'No catalog sources'): return ''
        if r.status_code != 200 or r.content[:6] != b'SIMPLE': return None
        t = Table.read(io.BytesIO(r.content)); out = []
        for q in t:
            s = np.hypot((q['ra'] - ra) * np.cos(np.radians(de)), q['dec'] - de) * 3600
            if s <= 1.0: out.append('%s at %.2f arcsec, mag g %s r %s i %s z %s' % ((str(q['type']).strip(), s) + tuple('%.1f' % (22.5 - 2.5 * np.log10(q['flux_' + b])) if q['flux_' + b] > 0 else '-' for b in 'griz')))
        return '; '.join(out)
    except Exception as e: return None

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[3])); OUT = []
    for g in cfg:
        t = time.time(); c = Chip(*g['chip']); c.zp(); print(g['chip'], 'fwhm px %.2f' % c.fwhm, 'shape', [round(float(v), 2) for v in c.shape], 'stars', len(c.S), 'tie', c.T['n'], c.T['N'], round(c.T['loo'], 3), 'zp', c.Z, 'hdr-gaia', c.hdr_vs_gaia, flush=True)
        oth = []
        for a in g['others']:
            try: d = Chip(*a); d.zp(); oth.append(d); print('  other', a, 'fwhm %.2f' % d.fwhm, 'zp', d.Z['zp'], d.tmid.isot, flush=True)
            except Exception as e: print('  other failed', a, repr(e)[:200], flush=True)
        for p in g['places']:
            p['in_dr10'] = g.get('in_dr10', False); o = measure(p, c, oth, legacy_cat); OUT.append(o)
            print(json.dumps({k: o.get(k) for k in ('id', 'label', 'snr', 'false_peak_chance', 'false_peak_chance_noise_only', 'offset_from_given_arcsec', 'mag', 'limit_5sigma_mag', 'shape', 'rule_fails', 'doubts')}), flush=True)
            for q in o['sources']: print('   src', q['label'], q['snr'], q['offset_from_given_arcsec'], q['mag'], q['shape'], q['rule_fails'], [(e.get('image'), e.get('best_snr_within_1arcsec'), e.get('limit_5sigma_mag'), e.get('found_within_1arcsec')) for e in q['other_nights']], flush=True)
        json.dump(OUT, open(sys.argv[2], 'w'), indent=1); print('time', round(time.time() - t), flush=True)
