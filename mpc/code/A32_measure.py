"""A32 (TMOA32): first code. Measures the object in single calibrated DECam chips.
Star shape = median stack of the chip's own stars; the same shape is fitted to the Gaia stars and to the object, so a lopsided shape cancels.
Usage: python measure.py   (writes meas.json)   Paths: IMG = chips, OTH = chips of other nights, cache = Gaia and Pan-STARRS answers."""
import os, sys, json, io, csv, time, warnings, numpy as np, requests
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import spline_filter, map_coordinates, gaussian_filter, binary_dilation, label
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
IMG = os.environ.get('IMG', '../../img/'); OTH = os.environ.get('OTH', 'other/'); UA = {'User-Agent': 'astro-research-client/1.0'}
HB = 8; HP = 12                     # fit box half size, star shape half size (pixels)
NPL = 300; BAD = (1, 3, 4, 5, 6, 8)
# rounded places from the older notes, only a start for the fit
T = [('c4d_180505_025518', 'decam-742574-S15', 172.3713, -24.5159), ('c4d_190129_050548', 'decam-817176-S19', 179.8417, -27.2011), ('c4d_190129_050647', 'decam-817177-N24', 179.8417, -27.2011),
     ('c4d_190129_090510', 'decam-817365-S19', 179.8388, -27.2030), ('c4d_190224_080229', 'decam-827105-N13', 179.1817, -27.3283), ('c4d_190712_000349', 'decam-872542-S8', 177.2429, -25.1022),
     ('c4d_210301_080100', 'decam-970178-N18', 189.3417, -30.4475), ('c4d_210302_063613', 'decam-970416-S23', 189.3127, -30.4472)]
def mad(v): v = np.asarray(v); return 1.4826 * np.median(abs(v - np.median(v)))
def get(fn, url, **kw):
    fn = 'cache/' + fn
    if not os.path.exists(fn):
        for k in range(4):
            try:
                r = requests.get(url, headers=UA, timeout=90, **kw)
                if r.status_code == 200 and ',' in r.text[:300]: open(fn, 'w').write(r.text); break
                err = r.status_code
            except Exception as e: err = repr(e)[:80]
            time.sleep(5 * (k + 1))
        else: raise RuntimeError(f'{fn} {err}')
    return list(csv.DictReader(open(fn)))
def num(r, k):
    try: return float(r[k])
    except Exception: return np.nan
def gaia(c, ra, de):
    q = f"SELECT ra,dec,pmra,pmdec,ref_epoch,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{de:.5f},0.175)) AND phot_g_mean_mag<20.6"
    R = get('gaia_' + c + '.csv', 'https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q))
    return np.array([[num(r, k) for k in ('ra', 'dec', 'pmra', 'pmdec', 'ref_epoch', 'phot_g_mean_mag', 'bp_rp', 'ruwe')] for r in R])
def ps1(c, ra, de):
    R = get('ps1_' + c + '.csv', 'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': round(ra, 5), 'dec': round(de, 5), 'radius': 0.15, 'nDetections.gte': 6, 'pagesize': 20000, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,iMeanKronMag]'})
    return np.array([[num(r, k) for k in ('raMean', 'decMean', 'gMeanPSFMag', 'rMeanPSFMag', 'iMeanPSFMag', 'zMeanPSFMag', 'iMeanKronMag')] for r in R])
class Chip:
    def __init__(s, c):
        f = next(d for d in (IMG, OTH) if os.path.exists(f'{d}{c}.image.fits')); s.c = c
        h = fits.open(f'{f}{c}.image.fits'); s.h = h[0].header; s.h1 = h[-1].header; s.a = h[-1].data.astype('f8'); s.w = WCS(s.h1)
        s.q = fits.open(f'{f}{c}.dq.fits')[-1].data.astype(int); s.bad = np.isin(s.q, BAD) | ~np.isfinite(s.a); s.ny, s.nx = s.a.shape
        s.exp = float(s.h['EXPTIME']); s.mjd = s.h['MJD-OBS'] + s.exp / 172800; s.band = s.h['FILTER'][0]; s.ep = 2000 + (s.mjd - 51544.5) / 365.25
        g = s.a[~s.bad][::17]; s.sky = np.median(g); s.sd = mad(g); s.a = np.where(np.isfinite(s.a), s.a - s.sky, 0); s.gain = 4.0
        s.sat = 0.7 * min(s.h1.get('SATURATA', 5e4), s.h1.get('SATURATB', 5e4)) - s.sky
        s.scale = np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix))) * 3600
        s.build()
    def cut(s, x, y, H=HB):
        i, j = int(round(x)), int(round(y))
        if i - H < 0 or j - H < 0 or i + H >= s.nx or j + H >= s.ny: return None
        return slice(j - H, j + H + 1), slice(i - H, i + H + 1), i, j
    def ell(s, x, y, H=HB, a=None, s0=1.8):
        """elliptical Gaussian: x, y, geometric width, axis ratio, flux"""
        c = s.cut(x, y, H)
        if c is None: return None
        b = (s.a if a is None else a)[c[0], c[1]]; ok = ~s.bad[c[0], c[1]]; yy, xx = np.mgrid[-H:H + 1, -H:H + 1]
        def m(p):
            X = xx - p[1]; Y = yy - p[2]; ct, st = np.cos(p[5]), np.sin(p[5]); u = X * ct + Y * st; v = -X * st + Y * ct
            return (p[0] * np.exp(-u**2 / 2 / p[3]**2 - v**2 / 2 / p[4]**2) + p[6] - b)[ok] / s.sd
        best = None
        for th in (0.3, 1.1):
            r = least_squares(m, [max(b[H - 1:H + 2, H - 1:H + 2].mean(), s.sd), x - c[2], y - c[3], s0 * 1.1, s0 * .9, th, 0], bounds=([0, -H, -H, .3, .3, -9, -np.inf], [np.inf, H, H, 9, 9, 9, np.inf]), max_nfev=60)
            if best is None or r.cost < best.cost: best = r
        p = best.x; A, B = max(p[3:5]), min(p[3:5]); return c[2] + p[1], c[3] + p[2], np.sqrt(A * B), A / B, p[0] * 2 * np.pi * A * B, np.degrees(p[5] + (0 if p[3] >= p[4] else np.pi / 2)) % 180
    def build(s):
        ra0, de0 = s.w.all_pix2world(s.nx / 2, s.ny / 2, 0); s.g = gaia(s.c, float(ra0), float(de0)); g = s.g; ok = np.isfinite(g[:, 2]); g = g[ok]; dt = s.ep - g[:, 4]
        s.gra = g[:, 0] + g[:, 2] * dt / 3.6e6 / np.cos(np.radians(g[:, 1])); s.gde = g[:, 1] + g[:, 3] * dt / 3.6e6; s.gg = g[:, 5]; s.gc = g[:, 6]; s.ru = g[:, 7]
        s.px, s.py = s.w.all_world2pix(s.gra, s.gde, 0, quiet=True)
        L = []
        for k in range(len(s.px)):
            c = s.cut(s.px[k], s.py[k], HP)
            if c is None or not s.gg[k] > 15.5: continue
            d = np.hypot(s.px - s.px[k], s.py - s.py[k]); d[k] = 99
            if d.min() < 16 or s.a[c[0], c[1]].max() > s.sat or s.bad[c[0], c[1]].any(): continue
            r = s.ell(s.px[k], s.py[k])
            if r and np.hypot(r[0] - s.px[k], r[1] - s.py[k]) < 5 and r[4] > 0: L.append((k,) + r)
        L = np.array(L); w0 = np.median(L[:, 3]); L = L[(abs(L[:, 3] / w0 - 1) < .15) & (L[:, 4] < np.median(L[:, 4]) + .15)]; s.L = L; s.width = float(np.median(L[:, 3])); s.axis = float(np.median(L[:, 4]))
        X = L[:, 1]; Y = L[:, 2]
        for it in range(2):
            o = np.argsort(-L[:, 5])[:60]; st = []
            for k in o:
                c = s.cut(X[k], Y[k], HP); b = s.a[c[0], c[1]]; b = b - np.median(np.r_[b[0], b[-1], b[:, 0], b[:, -1]]); yy, xx = np.mgrid[-HP:HP + 1, -HP:HP + 1]
                m = map_coordinates(b, [yy + HP + Y[k] - c[3], xx + HP + X[k] - c[2]], order=3, mode='nearest'); st.append(m / m[HP - 6:HP + 7, HP - 6:HP + 7].sum())
            P = np.median(st, 0); s.P = P / P.sum(); s.Ps = spline_filter(s.P, order=3)
            F = [s.fit(X[k], Y[k]) for k in range(len(X))]; X = np.array([f['x'] if f else np.nan for f in F]); Y = np.array([f['y'] if f else np.nan for f in F])
            ok = np.isfinite(X); L = L[ok]; X = X[ok]; Y = Y[ok]; F = [f for f in F if f]
        s.sx, s.sy, s.sf = X, Y, np.array([f['flux'] for f in F]); s.L = L; k = L[:, 0].astype(int); s.k = k
        # tie: sky offset (image WCS minus Gaia) as a linear function of the pixel
        sr, sd_ = s.w.all_pix2world(X, Y, 0); s.dE = (sr - s.gra[k]) * np.cos(np.radians(s.gde[k])) * 3600; s.dN = (sd_ - s.gde[k]) * 3600; use = (s.sf > 0) & (s.ru[k] < 1.4) & (s.gg[k] < 20) & (np.hypot(s.dE - np.median(s.dE), s.dN - np.median(s.dN)) < .5)
        s.tie = {}
        for name, nt in (('linear', 3), ('quadratic', 6)):
            A = s.terms(X, Y)[:, :nt]; u = use.copy()
            for _ in range(8):
                ce = np.linalg.lstsq(A[u], s.dE[u], rcond=None)[0]; cn = np.linalg.lstsq(A[u], s.dN[u], rcond=None)[0]; re = s.dE - A @ ce; rn = s.dN - A @ cn; sc = max(mad(re[u]), mad(rn[u]), .004); u2 = use & (np.hypot(re, rn) < 3.5 * sc)
                if (u2 == u).all(): break
                u = u2
            n = int(u.sum()); s.tie[name] = dict(ce=ce, cn=cn, n=n, rE=float(np.sqrt((re[u]**2).sum() / (n - nt))), rN=float(np.sqrt((rn[u]**2).sum() / (n - nt))), C=np.linalg.inv(A[u].T @ A[u]), u=u, re=re, rn=rn)
        col = (s.gc[k] > .7) & (s.gc[k] < 1.6) & (s.sf > 0); z = s.gg[k][col] + 2.5 * np.log10(s.sf[col]); s.zg = float(np.median(z)); s.zgn = int(col.sum()); s.zgs = float(mad(z))
        G = gaussian_filter(np.where(s.bad, 0, s.a), s.width); s.G = G; s.src = binary_dilation(G > 5 * mad(G[~s.bad][::17]), iterations=5)
    def terms(s, x, y): X = (np.atleast_1d(x) - s.nx / 2) / 1000; Y = (np.atleast_1d(y) - s.ny / 2) / 1000; return np.c_[np.ones(len(X)), X, Y, X * X, X * Y, Y * Y]
    def shape(s, dx, dy, H): yy, xx = np.mgrid[-H:H + 1, -H:H + 1]; return map_coordinates(s.Ps, [yy - dy + HP, xx - dx + HP], order=3, prefilter=False, mode='constant')
    def fit(s, x, y, H=HB, a=None, free=True):
        """star-shape fit (flux, x, y, background), masked pixels left out"""
        c = s.cut(x, y, H)
        if c is None: return None
        b = (s.a if a is None else a)[c[0], c[1]]; ok = ~s.bad[c[0], c[1]]; X, Y = x - c[2], y - c[3]; w = np.ones_like(b) / s.sd**2; n = 15 if free else 1
        for it in range(n):
            P = s.shape(X, Y, H); C = [P, np.ones_like(P)]
            if free: e = .05; C += [(s.shape(X + e, Y, H) - s.shape(X - e, Y, H)) / 2 / e, (s.shape(X, Y + e, H) - s.shape(X, Y - e, H)) / 2 / e]
            M = np.array([q[ok] for q in C]).T; W = w[ok]; N = M.T @ (M * W[:, None])
            try: V = np.linalg.inv(N)
            except Exception: return None
            p = V @ (M.T @ (W * b[ok])); f = p[0]; w = 1 / (s.sd**2 + np.clip(f * P, 0, None) / s.gain)
            if not free: break
            if f <= 0: return None
            st = np.clip([p[2] / f, p[3] / f], -.6, .6); X += st[0]; Y += st[1]
            if abs(X) > H - 3 or abs(Y) > H - 3: return None
            if np.hypot(*st) < 1e-3: break
        r = (b - p[0] * P - p[1]); r[~ok] = 0; sg = np.sqrt(1 / w)
        return dict(x=c[2] + X, y=c[3] + Y, flux=p[0], ef=np.sqrt(V[0, 0]), ex=np.sqrt(V[2, 2]) / p[0] if free else 0, ey=np.sqrt(V[3, 3]) / p[0] if free else 0, bg=p[1], chi2=float((r[ok]**2 * w[ok]).sum() / (ok.sum() - 4)), over=float((r / sg)[max(0, H - 4):H + 5, max(0, H - 4):H + 5].max()), nbad=int((~ok).sum()))
    def sky_of(s, x, y, model='linear'):
        t = s.tie[model]; A = s.terms(x, y)[:, :len(t['ce'])]; ra, de = s.w.all_pix2world(x, y, 0); de2 = de - (A @ t['cn'])[0] / 3600; v = np.sqrt((A @ t['C'] @ A.T)[0, 0])
        return float(ra - (A @ t['ce'])[0] / 3600 / np.cos(np.radians(de2))), float(de2), v * t['rE'], v * t['rN']
    def pix_of(s, ra, de):
        """pixel of a Gaia-frame place"""
        x, y = map(float, s.w.all_world2pix(ra, de, 0, quiet=True))
        for _ in range(3):
            a, b = s.w.all_pix2world(x, y, 0); r, d, *_a = s.sky_of(x, y); x, y = map(float, s.w.all_world2pix(ra + float(a) - r, de + float(b) - d, 0, quiet=True))
        return x, y
    def blanks(s, x, y, n, R=500, seed=1, edge=None):
        rng = np.random.default_rng(seed); out = []
        for _ in range(40 * n):
            if edge is None: u, v = x + rng.uniform(-R, R), y + rng.uniform(-R, R)
            else: u, v = x + rng.uniform(-.5, .5) if edge == 'x' else rng.uniform(0, s.nx), y + rng.uniform(-.5, .5) if edge == 'y' else rng.uniform(0, s.ny)
            c = s.cut(u, v, HB)
            if c is None or np.hypot(u - x, v - y) < 20 or s.src[c[0], c[1]][HB - 5:HB + 6, HB - 5:HB + 6].any() or (s.bad[c[0], c[1]].any() if edge is None else s.bad[c[0], c[1]].mean() > .5): continue
            out.append((u, v))
            if len(out) == n: break
        return out
    def noise(s, x, y, n=NPL, edge=None): B = s.blanks(x, y, n, edge=edge); f = np.array([s.fit(u, v, free=False)['flux'] for u, v in B]); return mad(f), len(B), float(np.median(f))
    def plant(s, x, y, flux, n=NPL, edge=None, shapes=True, H=HB):
        out = []; rng = np.random.default_rng(7); B = s.blanks(x, y, n, seed=2, edge=edge)
        for u, v in B:
            c = s.cut(u, v, HB); yy = s.shape(u - c[2], v - c[3], HB) * flux; keep = s.a[c[0], c[1]].copy(); s.a[c[0], c[1]] += yy + rng.normal(size=yy.shape) * np.sqrt(np.clip(yy, 0, None) / s.gain)
            f = s.fit(u + rng.uniform(-1, 1), v + rng.uniform(-1, 1), H); e = s.ell(u, v, s0=s.width) if shapes else None
            s.a[c[0], c[1]] = keep
            if f and np.hypot(f['x'] - u, f['y'] - v) < 3: out.append((f['x'] - u, f['y'] - v, f['flux'], e[2] if e else np.nan, e[3] if e else np.nan))
        return np.array(out), len(B)
    def peak(s, ra, de, rad, nz):
        """largest forced S/N within rad arcsec of a sky place (0.25 pixel... step 0.5 pixel)"""
        x, y = s.pix_of(ra, de); R = rad / s.scale; best = -99; at = None; n = 0
        for u in np.arange(-np.ceil(R), np.ceil(R) + .1, .5):
            for v in np.arange(-np.ceil(R), np.ceil(R) + .1, .5):
                if np.hypot(u, v) > R: continue
                f = s.fit(x + u, y + v, free=False)
                if f is None: return None
                if f['flux'] / nz > best: best = f['flux'] / nz; at = np.hypot(u, v) * s.scale
        c = s.cut(x, y, 4); return best, at, int(s.bad[c[0], c[1]].sum())
def main():
    res = json.load(open('meas.json')) if os.path.exists('meas.json') and '-r' in sys.argv else {}
    for im, c, ra, de in T:
        if im in res: continue
        t0 = time.time(); s = Chip(c); x0, y0 = s.w.all_world2pix(ra, de, 0); x0, y0 = float(x0), float(y0)
        # brightest smoothed pixel within 2 arcsec of the rounded place, then the fit
        j, i = np.mgrid[max(0, int(y0) - 12):min(s.ny, int(y0) + 13), max(0, int(x0) - 12):min(s.nx, int(x0) + 13)]; d = np.hypot(i - x0, j - y0) * s.scale; v = np.where(d < 2, s.G[j, i], -1e9); k = np.argmax(v); f = s.fit(float(i.flat[k]), float(j.flat[k]))
        x, y = f['x'], f['y']; e = s.ell(x, y, s0=s.width); nz, nb, off = s.noise(x, y); pl, npl = s.plant(x, y, f['flux']); RA, DE, tE, tN = s.sky_of(x, y); Rq, Dq, *_ = s.sky_of(x, y, 'quadratic')
        edge = min(x, y, s.nx - 1 - x, s.ny - 1 - y); cx, cy = mad(pl[:, 0]) * s.scale, mad(pl[:, 1]) * s.scale
        M = s.w.pixel_scale_matrix * 3600; cE = float(np.hypot(M[0, 0] * mad(pl[:, 0]), M[0, 1] * mad(pl[:, 1]))); cN = float(np.hypot(M[1, 0] * mad(pl[:, 0]), M[1, 1] * mad(pl[:, 1])))
        ct = s.cut(x, y, 4); jj, ii = np.mgrid[ct[0], ct[1]]; near = s.q[ct[0], ct[1]][np.hypot(ii - x, jj - y) <= 4]; tl = s.tie['linear']; tq = s.tie['quadratic']; cb = np.cos(np.radians(DE)); box = {}
        for H in (5, 6, 7, 10, 12):
            g = s.fit(x, y, H)
            if g: r_, d_, *_ = s.sky_of(g['x'], g['y']); box[H] = ((r_ - RA) * cb * 3600, (d_ - DE) * 3600)
        utc = np.datetime64(s.h['DATE-OBS']) + np.timedelta64(int(round(s.exp * 5e8)) + 500000, 'ns')   # rounded to the millisecond
        R = dict(image=im, chip=c, band=s.band, exptime=s.exp, expnum=int(s.h['EXPNUM']), program=s.h['PROPID'], airmass=float(s.h['AIRMASS']), utc_mid=str(utc)[:23], mjd_mid=s.mjd, mid_from_mjd_end_s=(s.h['MJD-END'] - s.h['MJD-OBS']) * 43200 - s.exp / 2,
                 openshut_minus_start_s=float((np.datetime64(s.h['OPENSHUT']) - np.datetime64(s.h['DATE-OBS'])) / np.timedelta64(1, 'us') / 1e6), x=x, y=y, edge=edge, ra=RA, dec=DE, sn=f['flux'] / nz, flux=f['flux'], noise=nz, nblank=nb, blank_median=off / nz, width_ratio=e[2] / s.width, axis=e[3], axis_pa=e[5], star_axis=s.axis, fwhm=s.width * 2.3548 * s.scale,
                 ell_dE=float(M[0] @ [e[0] - x, e[1] - y]), ell_dN=float(M[1] @ [e[0] - x, e[1] - y]), plants=npl, plants_back=len(pl), plant_bias=[float(np.median(pl[:, 0])) * s.scale, float(np.median(pl[:, 1])) * s.scale], frac_axis=float(np.mean(pl[:, 4] >= e[3])), frac_axis16=float(np.mean(pl[:, 4] >= 1.6)), plant_width=[float(q) for q in np.nanpercentile(pl[:, 3] / s.width, [2.5, 50, 97.5])],
                 cent_E=cE, cent_N=cN, n_gaia=tl['n'], tie_rms=[tl['rE'], tl['rN']], tie_E=tE, tie_N=tN, quad_dE=(Rq - RA) * cb * 3600, quad_dN=(Dq - DE) * 3600, n_quad=tq['n'], chi2=f['chi2'], over=f['over'], flags={int(a): int(b) for a, b in zip(*np.unique(near, return_counts=True))}, box={str(a): b for a, b in box.items()}, zg=s.zg, magG=s.zg - 2.5 * np.log10(f['flux']), zg_n=s.zgn)
        if edge < 60:
            ax = 'x' if min(x, s.nx - 1 - x) < min(y, s.ny - 1 - y) else 'y'; n2, nn, o2 = s.noise(x, y, 150, edge=ax); p2, m2 = s.plant(x, y, f['flux'], 150, edge=ax); R['edge_plants'] = dict(n=m2, back=len(p2), noise_ratio=n2 / nz, sn=f['flux'] / n2, sx=mad(p2[:, 0]) * s.scale, sy=mad(p2[:, 1]) * s.scale, bias=[float(np.median(p2[:, 0])) * s.scale, float(np.median(p2[:, 1])) * s.scale])
        # color refraction measured on the stars of the image: residual toward the zenith against BP-RP
        HA = s.h['HA'].split(':'); ha = (abs(float(HA[0])) + float(HA[1]) / 60) * (-1 if HA[0].startswith('-') else 1) * 15; lat = np.radians(-30.169); hr = np.radians(ha); dd = np.radians(DE); pa = np.arctan2(np.sin(hr), np.tan(lat) * np.cos(dd) - np.sin(dd) * np.cos(hr)); u = tl['u'] & np.isfinite(s.gc[s.k]); zr = tl['re'] * np.sin(pa) + tl['rn'] * np.cos(pa); co = s.gc[s.k]
        B = np.c_[np.ones(u.sum()), co[u]]; cf = np.linalg.lstsq(B, zr[u], rcond=None)[0]; er = np.sqrt(np.linalg.inv(B.T @ B)[1, 1]) * (zr[u] - B @ cf).std(); R['dcr'] = dict(pa=float(np.degrees(pa)), slope=float(cf[1]), err=float(er), star_color=float(co[u].mean()), shift=float(cf[1] * (0.95 - co[u].mean())))
        try:
            P = ps1(c, RA, DE); bi = 2 + 'griz'.index(s.band); gr = P[:, 2] - P[:, 3]; ok = (gr > .3) & (gr < 1.2) & (P[:, bi] > 16.5) & (P[:, bi] < 20.5) & (abs(P[:, 4] - P[:, 6]) < .1); P = P[ok]; px, py = s.w.all_world2pix(P[:, 0], P[:, 1], 0, quiet=True); Z = []
            for a, b, m in zip(px, py, P[:, bi]):
                k = np.hypot(s.sx - a, s.sy - b)
                if len(k) and k.min() < 2.5: Z.append(m + 2.5 * np.log10(s.sf[k.argmin()]))
            Z = np.array(Z); Z = Z[abs(Z - np.median(Z)) < 4 * max(mad(Z), .02)] if len(Z) else Z
            if len(Z) >= 8: R.update(mag=float(np.median(Z) - 2.5 * np.log10(f['flux'])), mag_err=float(np.hypot(1.0857 * nz / f['flux'], max(mad(Z) / np.sqrt(len(Z)), .02))), n_ps1=len(Z), zp_scatter=float(mad(Z)))
            else: R['n_ps1'] = len(Z)
        except Exception as ex: R['ps1_err'] = repr(ex)[:100]
        np.save(f'stamp_{im}.npy', s.a[max(0, int(y) - 30):int(y) + 31, max(0, int(x) - 30):int(x) + 31]); res[im] = R; json.dump(res, open('meas.json', 'w'), indent=1)
        print(im, s.band, R['utc_mid'], '%.7f %.7f SN %.1f w %.2f ax %.2f (plants %.3f) cent %.3f %.3f tie %.3f %.3f n %d rms %.3f %.3f quad %.3f %.3f edge %.0f over %.1f chi2 %.2f' % (RA, DE, R['sn'], R['width_ratio'], R['axis'], R['frac_axis'], cE, cN, tE, tN, tl['n'], tl['rE'], tl['rN'], R['quad_dE'], R['quad_dN'], edge, f['over'], f['chi2']), 'flags', R['flags'], 'mag', R.get('mag'), R.get('mag_err'), R.get('n_ps1'), 'G', round(R['magG'], 2), R.get('ps1_err', ''), '%.0fs' % (time.time() - t0), flush=True)
if __name__ == '__main__': main()
