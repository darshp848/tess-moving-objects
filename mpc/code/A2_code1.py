"""Code 1 for object A2 (measuring library). Paths point to the work folder /tmp/w/A2_c1 of the session.
Star shape: elliptical Moffat plus a table of its mean residuals, from stars of the same image near the object.
Place: least squares of flux, x, y and constant background. Sky tie: Gaia DR3 moved to the date (proper motion, parallax),
offset polynomial of order 1 to 3 on top of the header's sky solution, order by leave-one-out scatter of the stars.
Errors: planted copies. S/N: fitted flux over the scatter of the same fit (place held) at blank places."""
import sys, json, os, warnings, numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from scipy.ndimage import map_coordinates, binary_dilation
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.signal import correlate2d
warnings.filterwarnings('ignore')
D = '/tmp/w/A2_c1/dl/'
LEAP = {2009: 34, 2010: 34, 2011: 34, 2012: 35, 2013: 35}

def norm_radec(ra, de): return np.asarray(ra) % 360, np.asarray(de)

# ---------------------------------------------------------------- images
def finish(im, box=64):
    a = im['a']; a = a.astype(np.float32).copy(); bad = im['bad'] | ~np.isfinite(a); a[bad] = 0
    a = np.ascontiguousarray(a); b = sep.Background(a, mask=bad, bw=box, bh=box, fw=3, fh=3); a = a - b.back(); a[bad] = 0
    im['a'] = a.astype(float); im['bad'] = bad; im['rms'] = b.rms().astype(float); im['sat'] = im.get('sat', np.inf); return im

def load_decam_viewer(key, mask=True):
    f = fits.open(D + f'{key}.image-data'); p, h = f[0].header, f[1].header; a = f[1].data.astype(float)
    bad = np.zeros(a.shape, bool); m = None
    if mask and os.path.exists(D + f'{key}.dq-data'): m = fits.open(D + f'{key}.dq-data')[1].data; bad = m != 0
    w = WCS(h); t0 = Time(p['DATE-OBS'][:26], scale='utc'); ex = float(p['EXPTIME'])
    return finish(dict(a=a, bad=bad, dq=m is not None, p2s=lambda x, y: w.all_pix2world(x, y, 0), s2p=lambda r, d: w.all_world2pix(r, d, 0), start=t0, exptime=ex, mid=t0 + ex / 86400 / 2, band=p['FILTER'][0], gain=float(h.get('GAINA', 4)), sat=.85 * h.get('SATURATE', 45000), scale=.262, fwhm=float(h['FWHM']), hdr=p, chip=str(h.get('DETPOS', key.split('-')[1])).strip(), stn='W84'))

def load_noirlab(fn):
    f = fits.open(D + fn); p, h = f[0].header, f[1].header; a = f[1].data.astype(float); bad = ~np.isfinite(a) | (a > .95 * h['SATURATE'])
    w = WCS(h); t0 = Time(p['DATE-OBS'][:26], scale='utc'); ex = float(p['EXPTIME'])
    return finish(dict(a=a, bad=bad, dq=False, p2s=lambda x, y: w.all_pix2world(x, y, 0), s2p=lambda r, d: w.all_world2pix(r, d, 0), start=t0, exptime=ex, mid=t0 + ex / 86400 / 2, band=p['FILTER'][0], gain=float(h['GAINA']), sat=.85 * h['SATURATE'], scale=.262, fwhm=float(h['FWHM']), hdr=p, chip=f[1].name, stn='W84'))

SDG = dict(g=[3.32, 3.855, 3.845, 3.995, 4.05, 4.035], r=[4.71, 4.6, 4.72, 4.76, 4.725, 4.895], i=[5.165, 6.565, 4.86, 4.885, 4.64, 4.76], z=[4.745, 5.155, 4.885, 4.775, 3.48, 4.69])
def load_sdss(run, cc, fld, band):
    """Row r is read at TAI(header, row 0) + r * C_OBS. Light on that row was gathered during the 53.907 s before. Middle = read time - 26.954 s = passage of the middle of the chip."""
    f = fits.open(D + f'frame-{band}-{run:06d}-{cc}-{fld:04d}.fits.bz2'); h = f[0].header; a = f[0].data.astype(float); w = WCS(h); ex = float(h['EXPTIME'])
    im = finish(dict(a=a, bad=np.zeros(a.shape, bool), dq=False, p2s=lambda x, y: w.all_pix2world(x, y, 0), s2p=lambda r, d: w.all_world2pix(r, d, 0), exptime=ex, band=band, gain=SDG[band][cc - 1] / h['NMGY'], scale=.396, fwhm=3.4, hdr=h, chip=f'{band}{cc}', stn='645', sat=30000 * h['NMGY']))
    def tmid(row): return Time(h['TAI'] / 86400 + (row * h['C_OBS'] * 1e-6 - ex / 2) / 86400, format='mjd', scale='tai').utc
    im['tmid'] = tmid; im['mid'] = tmid(744.); im['start'] = im['mid'] - ex / 2 / 86400; return im

def ps1wcs(h):
    w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [h['CRVAL1'], h['CRVAL2']]; w.wcs.crpix = [h['CRPIX1'], h['CRPIX2']]; w.wcs.cd = [[h['CDELT1'] * h['PC001001'], h['CDELT1'] * h['PC001002']], [h['CDELT2'] * h['PC002001'], h['CDELT2'] * h['PC002002']]]; return w
def load_ps1(name, ra, de, half=1400, suffix='.warp'):
    """Header MJD-OBS is TAI start of the exposure (file name holds the same in UTC); see time notes."""
    f = fits.open(D + name + suffix + '.fits'); h = f[-1].header; w = ps1wcs(h); x, y = w.all_world2pix(ra, de, 0); ny, nx = h['NAXIS2'], h['NAXIS1']
    x0, x1 = max(0, int(x) - half), min(nx, int(x) + half); y0, y1 = max(0, int(y) - half), min(ny, int(y) + half)
    a = f[-1].data[y0:y1, x0:x1].astype(float); bad = ~np.isfinite(a); m = None; mf = D + name + suffix + '.mask.fits'
    if os.path.exists(mf):
        g = fits.open(mf); m = g[-1].data[y0:y1, x0:x1].astype(int); bad |= (m & PSBAD) != 0
    t0 = Time(h['MJD-OBS'], format='mjd', scale='tai').utc; ex = float(h['EXPTIME'])
    return finish(dict(a=a, bad=bad, m=m, dq=m is not None, off=(x0, y0), full=(nx, ny), p2s=lambda X, Y: w.all_pix2world(np.asarray(X) + x0, np.asarray(Y) + y0, 0), s2p=lambda r, d: tuple(np.array(w.all_world2pix(r, d, 0)) - np.array([x0, y0]).reshape(2, *([1] * np.ndim(r)))), start=t0, exptime=ex, mid=t0 + ex / 2 / 86400, band=h['HIERARCH FPA.FILTERID'][0], gain=float(h['HIERARCH CELL.GAIN']), sat=30000, scale=.25, fwhm=4.6, hdr=h, chip='skycell ' + name[:8], stn='F51'))
PSBAD = 8575   # header MASK.VALUE: detector, flat, dark, blank, CTE, saturated, low, cosmic ray, CONV.BAD. The rest (suspect, spike, ghost, streak, star core, CONV.POOR) is listed, not cut

# ---------------------------------------------------------------- catalogues
def gaia(k, t):
    g = np.genfromtxt(D + f'gaia_{k}.csv', delimiter=',', skip_header=1); g = g[np.isfinite(g[:, 2])]; yr = (t.tdb.jd - 2457389.0) / 365.25
    e = get_body_barycentric('earth', t).xyz.to('au').value; r, d = np.radians(g[:, 0]), np.radians(g[:, 1]); plx = np.nan_to_num(g[:, 4]); plx[plx < 0] = 0
    fE = e[0] * np.sin(r) - e[1] * np.cos(r); fN = e[0] * np.cos(r) * np.sin(d) + e[1] * np.sin(r) * np.sin(d) - e[2] * np.cos(d)
    dE = g[:, 2] * yr + plx * fE; dN = g[:, 3] * yr + plx * fN
    return dict(ra=g[:, 0] + dE / 3.6e6 / np.cos(d), dec=g[:, 1] + dN / 3.6e6, G=g[:, 5], ruwe=g[:, 7], col=g[:, 6])
def ps1cat(k):
    c = np.genfromtxt(D + f'ps1cat_{k}.csv', delimiter=',', names=True); return c

# ---------------------------------------------------------------- star shape and fit
class PSF:
    def __init__(s, p, H): s.p = p; s.H = H; s.R = np.zeros((2 * H + 1, 2 * H + 1)); s.n = 1.; s.sum()
    def moff(s, X, Y): A, B, C, b = s.p; return np.clip(1 + A * X * X + B * Y * Y + C * X * Y, 1e-9, None) ** -b
    def sum(s):
        g = np.mgrid[-s.H:s.H + 1, -s.H:s.H + 1].astype(float); s.n = 1.; s.n = s(g[1], g[0]).sum()
    def __call__(s, X, Y):
        m = s.moff(X, Y)
        if s.R.any(): m = m + map_coordinates(s.R, [np.ravel(Y) + s.H, np.ravel(X) + s.H], order=3, mode='constant').reshape(np.shape(X))
        return m / s.n
    def fwhm(s): A, B, C, b = s.p; k = 2 ** (1 / b) - 1; ev = np.linalg.eigvalsh([[A, C / 2], [C / 2, B]]); return float(2 * np.sqrt(k / np.sqrt(ev[0] * ev[1])))

def stamp(im, x, y, H):
    i, j = int(round(float(x))), int(round(float(y))); ny, nx = im['a'].shape
    if i < H or j < H or i >= nx - H or j >= ny - H: return None
    s = np.s_[j - H:j + H + 1, i - H:i + H + 1]; return im['a'][s], im['bad'][s], im['rms'][s], i, j
def grid(H): g = np.mgrid[-H:H + 1, -H:H + 1].astype(float); return g[1], g[0]

def fit(im, P, x, y, H, free=True, scale=1., data=None, maxshift=None, n=25, bg=True):
    """returns flux, x, y, chi2, residual, model  (scale = width of the star shape in units of the stars')"""
    q = stamp(im, x, y, H)
    if q is None: return None
    a, b, r, i, j = q; a = a if data is None else data; X, Y = grid(H); m = (~b) & (np.hypot(X, Y) <= H + .3); dx, dy = x - i, y - j; x00, y00 = dx, dy; f = 0.
    if m.sum() < 12: return None
    for k in range(n if free else 2):
        var = r ** 2 + np.clip(f * P((X - dx) / scale, (Y - dy) / scale) / scale ** 2, 0, None) / im['gain']; w = 1 / np.sqrt(var[m]); M = P((X - dx) / scale, (Y - dy) / scale) / scale ** 2; c = [M[m]] + ([np.ones(m.sum())] if bg else [])
        if free and f != 0:
            e = .05; gx = (P((X - dx - e) / scale, (Y - dy) / scale) - P((X - dx + e) / scale, (Y - dy) / scale)) / (2 * e) / scale ** 2; gy = (P((X - dx) / scale, (Y - dy - e) / scale) - P((X - dx) / scale, (Y - dy + e) / scale)) / (2 * e) / scale ** 2; c += [f * gx[m], f * gy[m]]
        A = np.stack(c, 1) * w[:, None]
        try: s = np.linalg.lstsq(A, a[m] * w, rcond=None)[0]
        except np.linalg.LinAlgError: return None
        f = s[0]
        if free and len(c) > 2:
            sx, sy = np.clip(s[-2:], -.5, .5); dx += sx; dy += sy
            if maxshift and np.hypot(dx - x00, dy - y00) > maxshift: return None
            if abs(sx) + abs(sy) < 2e-4: break
    M = P((X - dx) / scale, (Y - dy) / scale) / scale ** 2; bgv = s[1] if bg else 0.; res = a - f * M - bgv; var = r ** 2 + np.clip(f * M, 0, None) / im['gain']
    return dict(f=f, x=i + dx, y=j + dy, chi2=float((res[m] ** 2 / var[m]).sum()), dof=int(m.sum()), res=res, var=var, M=M, m=m, bg=bgv)

def width(im, P, x, y, H, data=None):
    """star-shape size (1 = stars) with flux, place and background free"""
    def c(s):
        r = fit(im, P, x, y, H, scale=s, data=data, maxshift=4, n=8); return r['chi2'] if r else 1e9
    S = np.array([.35, .45, .55, .65, .75, .85, .95, 1.05, 1.15, 1.3, 1.45, 1.6, 1.8, 2.1, 2.5]); v = np.array([c(s) for s in S]); k = int(np.argmin(v))
    if k in (0, len(S) - 1): return float(S[k])
    a, b, d = S[k - 1:k + 2]; q = np.polyfit(S[k - 1:k + 2], v[k - 1:k + 2], 2); return float(np.clip(-q[1] / 2 / q[0], a, d)) if q[0] > 0 else float(b)

def prepare(im, key, ra, de, rad_psf=None, verbose=0):
    """star shape, star places, sky tie"""
    G = gaia(key, im['mid']); x, y = im['s2p'](G['ra'], G['dec']); ny, nx = im['a'].shape; T = cKDTree(np.c_[x, y]); fw = im['fwhm']; H = int(np.ceil(2.8 * fw)); im['H'] = H
    d = T.query(np.c_[x, y], k=2)[0][:, 1]; inn = (x > H + 2) & (x < nx - H - 3) & (y > H + 2) & (y < ny - H - 3); xt, yt = [float(v) for v in im['s2p'](ra, de)]; dist = np.hypot(x - xt, y - yt)
    S = []
    for k in np.where(inn & (d > 2.6 * fw) & (G['G'] > 13))[0]:
        q = stamp(im, x[k], y[k], H)
        if q is None: continue
        a, b, r, i, j = q; c = np.s_[H - int(fw):H + int(fw) + 1]
        if b[c, c].any() or a[c, c].max() > im['sat']: continue
        ap = a[np.hypot(*grid(H)) < 1.2 * fw].sum(); sn = ap / (r.mean() * np.sqrt(4.5) * fw)
        S.append((k, sn))
    S = np.array(S); k = S[:, 0].astype(int); o = k[(S[:, 1] > 60) & (S[:, 1] < 3000)]
    if len(o) < 12: o = k[S[:, 1] > 25]
    o = o[np.argsort(dist[o])][:45]; p = []
    X, Y = grid(H); fits_ = []
    for s in o:
        a, b, r, i, j = stamp(im, x[s], y[s], H); m = ~b
        def fu(q): return ((q[0] * np.clip(1 + q[3] * (X - q[1]) ** 2 + q[4] * (Y - q[2]) ** 2 + q[5] * (X - q[1]) * (Y - q[2]), 1e-6, None) ** -q[6] + q[7] - a) / np.sqrt(r ** 2 + np.clip(a, 0, None) / im['gain'] + (.02 * a) ** 2))[m]
        g0 = 4 * (2 ** (1 / 3) - 1) / fw ** 2
        try: z = least_squares(fu, [a[H - 1:H + 2, H - 1:H + 2].max(), x[s] - i, y[s] - j, g0, g0, 0, 3., 0], bounds=([0, -4, -4, 1e-4, 1e-4, -5, 1.3, -np.inf], [np.inf, 4, 4, 5, 5, 5, 12, np.inf]), x_scale=[max(a.max(), 1e-6), 1, 1, g0, g0, g0, 1, r.mean()], max_nfev=60).x; fits_.append(z)
        except Exception: pass
    z = np.array(fits_); b0 = float(np.clip(np.median(z[:, 6]), 2., 6.)); z2 = []
    for s, q0 in zip(o, z):     # same wings (beta) for all, then the median shape
        a, b, r, i, j = stamp(im, x[s], y[s], H); m = ~b
        def fv(q): return ((q[0] * np.clip(1 + q[3] * (X - q[1]) ** 2 + q[4] * (Y - q[2]) ** 2 + q[5] * (X - q[1]) * (Y - q[2]), 1e-6, None) ** -b0 + q[6] - a) / np.sqrt(r ** 2 + np.clip(a, 0, None) / im['gain'] + (.02 * a) ** 2))[m]
        g0 = 4 * (2 ** (1 / b0) - 1) / fw ** 2
        try: z2.append(np.r_[least_squares(fv, [a[H - 1:H + 2, H - 1:H + 2].max(), x[s] - i, y[s] - j, g0, g0, 0, 0], x_scale=[max(a.max(), 1e-6), 1, 1, g0, g0, g0, r.mean()], max_nfev=60).x[:6], b0])
        except Exception: pass
    z = np.array([q for q in z2 if 4 * q[3] * q[4] > q[5] ** 2 and q[3] > 0]); fwx = np.array([PSF(q[3:7], H).fwhm() for q in z]); ok = abs(fwx / np.median(fwx) - 1) < .15; im['fwhm_stars'] = [float(np.median(fwx)), float(fwx[ok].std())]
    P = PSF(np.median(z[ok][:, 3:7], 0), H); im['fwhm_fit'] = P.fwhm()
    for it in range(3):
        L = []; 
        for s in o:
            r = fit(im, P, x[s], y[s], H, maxshift=4)
            if r is None or r['f'] <= 0: continue
            i, j = int(round(float(x[s]))), int(round(float(y[s]))); res = r['res'] / r['f'] * P.n; res[~r['m']] = np.nan; res = np.where(np.isfinite(res), res, 0); L.append((map_coordinates(res, [Y + r['y'] - j + H, X + r['x'] - i + H], order=1, mode='constant'), abs(r['chi2'] / r['dof'])))
        if len(L) >= 8:
            R = np.median([l[0] for l in L], 0); R *= np.hypot(X, Y) < H - 1; P.R = P.R + R; P.sum()
            # keep the centre: centroid of star shape under its own Gaussian weight = 0
    im['npsf'] = len(L); im['P'] = P
    # star places
    Q = []
    for s in k:
        r = fit(im, P, x[s], y[s], H, maxshift=5)
        if r is None or r['f'] <= 0: continue
        core = np.hypot(X - (r['x'] - round(r['x'])), Y - (r['y'] - round(r['y']))) < fw; q = np.abs(r['res'][core]).max() / (r['f'] * r['M'].max())
        sn = r['f'] / (np.sqrt(r['var'][r['m']].mean()) * 1.5 * fw); ra1, de1 = im['p2s'](r['x'], r['y']); c = np.cos(np.radians(de))
        Q.append((s, r['x'], r['y'], r['f'], sn, ((ra1 - G['ra'][s] + 180) % 360 - 180) * c * 3600, (de1 - G['dec'][s]) * 3600, G['ruwe'][s], G['G'][s], q))
    Q = np.array(Q); im['stars'] = Q; u = Q[(Q[:, 4] > 15) & (Q[:, 7] < 1.4) & (Q[:, 9] < .6)]; 
    if im['stn'] == 'F51': u = u[np.hypot(u[:, 1] - xt, u[:, 2] - yt) < 1100]
    s0 = 1000.
    def des(X_, Y_, o_): a_, b_ = (np.asarray(X_) - xt) / s0, (np.asarray(Y_) - yt) / s0; return np.stack([a_ ** i * b_ ** j for i in range(o_ + 1) for j in range(o_ + 1 - i)], -1)
    best = None; im['loo'] = {}
    # one common clean star list: clipped about order 2 (order 1 when few)
    cl = np.ones(len(u), bool); oo = 2 if len(u) > 30 else 1
    for _ in range(10):
        A = des(u[:, 1], u[:, 2], oo); q = np.linalg.lstsq(A[cl], u[cl][:, 5:7], rcond=None)[0]; e = u[:, 5:7] - A @ q; sd = np.maximum(1.4826 * np.median(abs(e[cl] - np.median(e[cl], 0)), 0), .003); sg = np.sqrt(sd ** 2 + (.5 * im['fwhm'] * im['scale'] / u[:, 4])[:, None] ** 2); n = (abs(e) < 3.5 * sg).all(1)
        if (n == cl).all(): break
        cl = n
    v = u[cl]; W = 1 / np.sqrt(np.median(sd) ** 2 + (.5 * im['fwhm'] * im['scale'] / v[:, 4]) ** 2)
    for o_ in (0, 1, 2, 3):
        A = des(v[:, 1], v[:, 2], o_)
        if len(v) < 3 * A.shape[1]: continue
        Aw = A * W[:, None]; N = np.linalg.inv(Aw.T @ Aw); q = N @ (Aw.T @ (v[:, 5:7] * W[:, None])); e = v[:, 5:7] - A @ q; h = np.einsum('ij,jk,ik->i', Aw, N, Aw); l = e / (1 - h)[:, None]; wl = np.sqrt((l ** 2 * W[:, None] ** 2).sum() / (W ** 2).sum() / 2); im['loo'][o_] = float(wl)
        if best is None or wl < best[0]: s2 = (e ** 2 * W[:, None] ** 2).sum(0) / (len(v) - A.shape[1]); best = (wl, o_, q, np.sqrt(N[0, 0] * s2), e, len(v))
    im['order'] = best[1]; im['q'] = best[2]; im['tie'] = best[3]; im['n_gaia'] = best[5]; im['g_rms'] = np.sqrt((best[4] ** 2).mean(0)); im['used'] = v; im['corr'] = lambda X_, Y_: des(X_, Y_, best[1]) @ best[2]
    im['xt'], im['yt'] = xt, yt; return im

def sky(im, x, y):
    ra, de = im['p2s'](x, y); c = im['corr'](x, y); return float(ra - c[..., 0] / 3600 / np.cos(np.radians(de))), float(de - c[..., 1] / 3600)
def unsky(im, ra, de):
    x, y = [float(v) for v in im['s2p'](ra, de)]; c = im['corr'](x, y); return [float(v) for v in im['s2p'](ra + c[0] / 3600 / np.cos(np.radians(de)), de + c[1] / 3600)]

def blanks(im, x, y, n, rmax, seed=3):
    if 'seg' not in im:
        o, s = sep.extract(im['a'].astype(np.float32), 2.5, err=im['rms'].astype(np.float32), mask=im['bad'], minarea=5, segmentation_map=True, deblend_cont=1.); im['seg'] = binary_dilation(s > 0, iterations=int(im['fwhm'] * .8)); im['bd'] = binary_dilation(im['bad'], iterations=int(im['fwhm'] + 1))
    rng = np.random.default_rng(seed); ny, nx = im['a'].shape; H = im['H']; o = []
    for _ in range(200000):
        if len(o) >= n: break
        u = x + rng.uniform(-rmax, rmax); v = y + rng.uniform(-rmax, rmax)
        if not (H + 2 < u < nx - H - 3 and H + 2 < v < ny - H - 3) or np.hypot(u - x, v - y) < 3 * im['fwhm']: continue
        if im['seg'][int(round(v)), int(round(u))] or im['bd'][int(round(v)), int(round(u))]: continue
        o.append((u, v))
    return np.array(o)

def search(im, P, x, y, H, rad, data=None):
    """highest matched-filter value (flux and background, place held) on whole pixels inside rad -> start of the free fit"""
    R = int(np.ceil(rad)); q = stamp(im, x, y, H + R)
    if q is None: return None
    a, b, r, i, j = q; X, Y = grid(H); disk = (np.hypot(X, Y) <= H + .3) * 1.; K = P(X, Y) * disk; g = (~b) * 1.; a = np.where(b, 0, a)
    c = lambda p, k: correlate2d(p, k, mode='valid'); n, sk, skk, sa, sak = c(g, disk), c(g, K), c(g, K * K), c(a, disk), c(a, K); f = (n * sak - sk * sa) / np.clip(n * skk - sk ** 2, 1e-12, None)
    U, V = grid(R); f = np.where(np.hypot(U - (x - i), V - (y - j)) <= rad, f, -np.inf); k = np.unravel_index(np.argmax(f), f.shape); return float(f[k]), i + U[k], j + V[k]

def noise(im, x, y, n=300, rmax=None):
    B = blanks(im, x, y, n, rmax or 110 / im['scale']); F = np.array([r['f'] for r in (fit(im, im['P'], u, v, im['HF'], free=False) for u, v in B) if r]); m = np.median(F); s = 1.4826 * np.median(abs(F - m)); k = abs(F - m) < 5 * s; return B, float(max(F[k].std(), s)), int(k.sum()), float(m)

def measure(im, ra, de, seed=1, ninj=250, full=True):
    """object near ra,de. clauses 1,2,4 (in the image),5,6 with numbers"""
    P = im['P']; im['HF'] = HF = int(round(2.4 * im['fwhm_fit'])); x, y = im['s2p'](ra, de); c = im['corr'](float(x), float(y)); x, y = unsky(im, ra, de); sc = im['scale']
    s0 = search(im, P, x, y, HF, 1.5 / sc); r = fit(im, P, s0[1], s0[2], HF, maxshift=2.5 / sc)
    if r is None: return dict(fail='no fit')
    x, y, f = r['x'], r['y'], r['f']; B, sf, nb, md = noise(im, x, y); sn = f / sf; ra1, de1 = sky(im, x, y); o = dict(x=x, y=y, flux=f, sn=sn, n_blank=nb, blank_mean_over_sigma=md / sf, chi2_dof=r['chi2'] / r['dof'], ra_deg=ra1, dec_deg=de1, off_E=((ra1 - ra) * np.cos(np.radians(de)) * 3600), off_N=(de1 - de) * 3600)
    if not full: return o
    o['width_ratio'] = width(im, P, x, y, HF); st = im['stars']; b = st[(st[:, 4] > 40)][:60]; o['width_stars'] = float(np.median([width(im, P, q[1], q[2], HF) for q in b[:25]])) if len(b) else None
    # planted copies
    rng = np.random.default_rng(seed); I = blanks(im, x, y, ninj, 110 / sc, seed=seed + 10); d = []; wi = []; ff = []; lost = 0; X, Y = grid(HF); X2, Y2 = grid(HF + 12)
    for u, v in I:
        q = stamp(im, u, v, HF)
        if q is None: continue
        i, j = q[3], q[4]; WW = HF + 12; keep = np.s_[max(j - WW, 0):j + WW + 1, max(i - WW, 0):i + WW + 1]; old = im['a'][keep].copy()
        if old.shape != X2.shape: continue
        add = f * P(X2 - (u - i), Y2 - (v - j)); nadd = np.clip(add, 0, None); im['a'][keep] = old + add + rng.normal(0, 1, add.shape) * np.sqrt(nadd / im['gain'])
        jx, jy = rng.uniform(-.5, .5, 2); z = search(im, P, u + jx, v + jy, HF, 1.5 / sc) if sn < 12 else (0, u + jx, v + jy); t = fit(im, P, z[1], z[2], HF, maxshift=2.5 / sc) if z else None
        if t is None or np.hypot(t['x'] - u, t['y'] - v) * sc > 1.5: lost += 1
        else:
            r1 = im['p2s'](np.array([u, t['x']]), np.array([v, t['y']])); d.append(((r1[0][1] - r1[0][0]) * np.cos(np.radians(de)) * 3600, (r1[1][1] - r1[1][0]) * 3600)); ff.append(t['f']); wi.append(width(im, P, t['x'], t['y'], HF)) if len(wi) < 120 else None
        im['a'][keep] = old
    d = np.array(d); sd = d.std(0); k = (abs(d) < 4 * sd).all(1); o.update(centroid_ra=float(d[k].std(0)[0]), centroid_dec=float(d[k].std(0)[1]), centroid_bias=d[k].mean(0).tolist(), n_planted=len(d), planted_lost=lost, planted_flux=[float(np.mean(ff) / f), float(np.std(ff) / f)], width_range95=np.percentile(wi, [2.5, 97.5]).tolist())
    # clause 6 and 5
    core = np.hypot(X - (x - round(x)), Y - (y - round(y))) <= im['fwhm_fit']; q = fit(im, P, x, y, HF); z = q['res'] / np.sqrt(q['var']); o['max_core_sigma'] = float(z[core].max()); o['min_core_sigma'] = float(z[core].min()); o['masked_in_core'] = int(stamp(im, x, y, HF)[1][core].sum())
    nx, ny = im.get('full', im['a'].shape[::-1]); xo, yo = im.get('off', (0, 0)); o['mask_bits_core'] = np.unique(im['m'][round(y) - HF:round(y) + HF + 1, round(x) - HF:round(x) + HF + 1][core]).tolist() if im.get('m') is not None else None; o['edge_px'] = float(min(x + xo, y + yo, nx - 1 - x - xo, ny - 1 - y - yo)); o['x_image'] = x + xo; o['y_image'] = y + yo
    # clause 4 in the image itself: second source on the residual, 0.8 to 1.5 FWHM off (closer: the width tells)
    im2 = dict(im); a2 = im['a'].copy(); i, j = int(round(x)), int(round(y)); s = np.s_[j - HF - 12:j + HF + 13, i - HF - 12:i + HF + 13]
    X3, Y3 = grid(HF + 12)
    if a2[s].shape == X3.shape: a2[s] -= f * P(X3 - (x - i), Y3 - (y - j))
    im2['a'] = a2; g = np.arange(-1.5, 1.51, .25) * im['fwhm_fit']; L = [(t['f'], u, v) for u in g for v in g if .8 * im['fwhm_fit'] <= np.hypot(u, v) <= 1.5 * im['fwhm_fit'] for t in [fit(im2, P, x + u, y + v, HF, free=False)] if t]; t = max(L); o['neighbour'] = dict(flux_ratio=t[0] / f, sigma=t[0] / sf, dist_fwhm=float(np.hypot(t[1], t[2]) / im['fwhm_fit'])); o['sigma_flux'] = sf
    return o

def zeropoint(im, key, lo=15.5, hi=20.5):
    b = im['band']; c = ps1cat(key)
    if b not in 'griz': return None
    m = c[f'{b}MeanPSFMag']; gr = c['gMeanPSFMag'] - c['rMeanPSFMag']; k = (m > lo) & (m < hi) & (gr > .4) & (gr < 1.2) & (c['gMeanPSFMag'] > 0) & (c['rMeanPSFMag'] > 0) & (abs(m - c[f'{b}MeanKronMag']) < .1) & (c['nDetections'] > 8); c = c[k]; x, y = im['s2p'](c['raMean'], c['decMean']); T = cKDTree(np.c_[x, y]); Q = im['stars']; d, i = T.query(Q[:, 1:3]); u = (d < 1.2 / im['scale']) & (Q[:, 4] > 20) & (Q[:, 9] < .5)
    if im['stn'] == 'F51': u &= np.hypot(Q[:, 1] - im['xt'], Q[:, 2] - im['yt']) < 1000
    z = c[f'{b}MeanPSFMag'][i[u]]; f = []
    for q in Q[u]: r = fit(im, im['P'], q[1], q[2], im['HF']); f.append(r['f'] if r else np.nan)
    z = z + 2.5 * np.log10(np.array(f)); z = z[np.isfinite(z)]; k = np.ones(len(z), bool)
    if len(z) < 3: return None
    for _ in range(8): md = np.median(z[k]); s = max(1.4826 * np.median(abs(z[k] - md)), .01); k = abs(z - md) < 3 * s
    return float(np.median(z[k])), float(z[k].std()), int(k.sum())
