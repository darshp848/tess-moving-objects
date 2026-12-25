"""Images for follow.py: fetch cutouts, tie them to Gaia, turn them into maps of star-shaped light on one sky grid.
The star-shape fit is taken from tools/archive/css.py (branch archive-hunt), the one-day clock fix from css_dates.py there.
Archives: G96 = Mt Lemmon 1.5 m (NASA PDS, service CATCH), DECAM = Legacy Surveys viewer, CFHT = CADC. No account anywhere."""
import gzip, hashlib, io, re, threading, time, warnings, numpy as np, requests
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates, median_filter, spline_filter, binary_dilation, uniform_filter
from scipy.optimize import least_squares
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
from numba import njit
warnings.filterwarnings('ignore')
W = Path(__file__).resolve().parents[2] / 'fudata'; (W / 'cut').mkdir(parents=True, exist_ok=True); (W / 'gaia').mkdir(exist_ok=True)
H = 6; oy, ox = np.mgrid[-H:H + 1, -H:H + 1]; SUB = (np.arange(3) - 1) / 3.; _loc = threading.local(); _gate = {}; _lk = threading.Lock()
off = lambda ra, de, e, n: (ra + np.asarray(e) / 3600 / np.cos(np.radians(de)), de + np.asarray(n) / 3600)


def get(url, params=None, tries=5, timeout=90, ok=lambda z: True):
    """At most 3 requests at once to one host; 30 s pause after a 503 or 429."""
    host = url.split('/')[2]
    with _lk: g = _gate.setdefault(host, threading.Semaphore(3))
    if not hasattr(_loc, 's'): _loc.s = requests.Session()
    er = ''
    for k in range(tries):
        try:
            with g: z = _loc.s.get(url, params=params, timeout=(15, timeout))
            if z.ok and ok(z): return z
            er = str(z.status_code)
            if z.status_code in (400, 404): break
            if z.status_code in (429, 503): time.sleep(30)
        except requests.RequestException as e: er = type(e).__name__
        time.sleep(2 + 3 * k)
    raise IOError(f'{host}: {er}')


def fix(jd, product):
    n = product.split(':')[-1]
    if not n.startswith(('g96', 'i52', '703')): return jd
    h = (Time(jd, format='jd').datetime - datetime.strptime(n.split('_')[1], '%Y%m%d')).total_seconds() / 3600; return jd - np.floor(h / 24)


def catch(ra, de, a, b, radius=1., src='catalina_lemmon'):
    """Images of one place. a, b: JD (UTC). radius arcmin that must lie on the image."""
    z = get('https://catch-api.astro.umd.edu/fixed', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', sources=src, start_date=Time(a, format='jd').iso[:16], stop_date=Time(b, format='jd').iso[:16], radius=round(radius, 2), intersection_type='ImageContainsArea'))
    return [dict(archive='G96', image=v['product_id'].split(':')[-1], jd=float(fix((v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5, v['product_id'])), url=v['cutout_url'].split('?')[0], filt=v['filter'], exptime=v['exposure']) for v in z.json()['data'] if v['cutout_url']]


def gaia(ra, de, r):
    """Gaia DR3 (VizieR copy at Harvard): ra, de, pmra, pmde, G, BP-RP, RUWE."""
    f = W / 'gaia' / f'{ra:.2f}_{de:+.2f}_{r:.2f}.npy'
    if f.exists(): return np.load(f)
    z = get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c={ra:.4f}{de:+.4f}&-c.rm={r*60:.1f}&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag,BP-RP,RUWE&-out.max=50000&Gmag=%3C21', ok=lambda z: sum(l[:1].isdigit() for l in z.text.splitlines()) > 3)      # an empty table is a server failure here: try again
    a = np.array([[float(x) if x.strip() else np.nan for x in l.split('\t')] for l in z.text.splitlines() if l[:1].isdigit() and l.count('\t') == 6])
    if len(a) < 4: raise IOError('Gaia: no stars')
    a = a[np.isfinite(a[:, 4])]; a[:, 2:4] = np.nan_to_num(a[:, 2:4]); np.save(f, a); return a


def pixels(v, ra, de, half):
    """Array and WCS of a cutout of half-size `half` arcsec around a place."""
    f = W / 'cut' / (hashlib.md5(f"{v['archive']}{v['image']}{v.get('ccd')}{ra:.3f}{de:.3f}{half:.0f}{'b2' if v['archive'] == 'CFHT' else ''}".encode()).hexdigest()[:18] + '.npz')
    if f.exists(): z = np.load(f); return z['a'].astype(float), WCS(fits.Header.fromstring(str(z['h']), sep='\n')), float(z['gain'])
    if v['archive'] == 'G96':
        z = get(v['url'], dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', size=f'{half/30:.2f}arcmin', format='fits'), ok=lambda z: z.content[:6] == b'SIMPLE'); h = fits.open(io.BytesIO(z.content))[0]; a, hd, b, gain = h.data.astype('f4'), h.header, 1, float(h.header.get('GAIN', 2.6))
    elif v['archive'] == 'DECAM':
        z = get(f"https://www.legacysurvey.org/viewer/image-data/{v['layer']}/{v['ccd'].replace(' ', '-')}").content; h = fits.open(io.BytesIO(gzip.decompress(z) if z[:2] == b'\x1f\x8b' else z))[-1]; a, hd, b, gain = h.data.astype('f4'), h.header, 2, 4.
    else:
        z = get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', dict(ID=f"cadc:CFHT/{v['image']}p.fits.fz", CIRCLE=f'{ra:.5f} {de:.5f} {half/3600:.5f}'), timeout=180).content; q = [x for x in fits.open(io.BytesIO(z)) if x.data is not None and x.data.ndim == 2]
        inside = lambda x: (lambda p: min(p[0], p[1], x.data.shape[1] - p[0], x.data.shape[0] - p[1]))(WCS(x.header).all_world2pix(ra, de, 0))
        h = max(q, key=inside); a, hd, b, gain = h.data.astype('f4'), h.header, 2, 1.6
    w = WCS(hd)
    if b > 1:                       # cut, then add b x b pixels
        s = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600; x, y = [int(round(float(q))) for q in w.all_world2pix(ra, de, 0)]; k = int(half / s); x0, y0 = max(0, x - k), max(0, y - k); a = a[y0:max(y0, y + k), x0:max(x0, x + k)]; n, m = a.shape[0] // b, a.shape[1] // b
        if min(n, m) < 40: raise IOError('edge of the chip')
        a = a[:n * b, :m * b].reshape(n, b, m, b); a = np.where((a == 0).any((1, 3)), np.nan, a.mean((1, 3)))
        # the new header: straight fit of the old solution, good to 0.01 arcsec over some arcmin
        yy, xx = [q.ravel() for q in np.mgrid[0:n:9j, 0:m:9j]]; r, d = w.all_pix2world(x0 + (xx + .5) * b - .5, y0 + (yy + .5) * b - .5, 0); from astropy.wcs.utils import fit_wcs_from_points; from astropy.coordinates import SkyCoord
        w = fit_wcs_from_points((xx, yy), SkyCoord(r, d, unit='deg'), proj_point='center', projection='TAN'); gain *= b * b
    hs = w.to_header(relax=True).tostring(sep='\n'); np.savez_compressed(f, a=a, h=hs, gain=gain); return np.asarray(a, float), WCS(fits.Header.fromstring(hs, sep='\n')), gain


def psf(dx, dy, p):
    fw, be, e1, e2 = p; al = fw / 2 / np.sqrt(2 ** (1 / be) - 1); s = 0.
    for u in SUB:
        for v in SUB: x, y = dx + u, dy + v; s = s + (1 + (x * x * (1 + e1) + y * y * (1 - e1) + 2 * e2 * x * y) / al ** 2) ** -be
    return s / 9 * (be - 1) / (np.pi * al ** 2) * np.sqrt(max(1 - e1 ** 2 - e2 ** 2, .1))


@njit(cache=True)
def _resid(t, Q, x, y, sg):
    """Residuals of the star shape fitted to small images Q (n, 13, 13), flux and sky free for each star."""
    n = len(Q); h = (Q.shape[1] - 1) // 2; Z = np.empty((n, Q.shape[1], Q.shape[1])); F = np.empty(n); fw, be, e1, e2 = t[0], t[1], t[2], t[3]; al2 = (fw / 2) ** 2 / (2 ** (1 / be) - 1); nm = (be - 1) / (np.pi * al2) * np.sqrt(max(1 - e1 * e1 - e2 * e2, .1)) / 9; P = np.empty(Q.shape[1:])
    for k in range(n):
        a = b = c = d = g = 0.
        for j in range(P.shape[0]):
            for i in range(P.shape[0]):
                v = 0.; dx, dy = i - h - x[k] - t[4], j - h - y[k] - t[5]
                for p in (-1 / 3, 0., 1 / 3):
                    for q in (-1 / 3, 0., 1 / 3): X, Y = dx + p, dy + q; v += (1 + (X * X * (1 + e1) + Y * Y * (1 - e1) + 2 * e2 * X * Y) / al2) ** -be
                P[j, i] = v = v * nm; w = 1 / sg[k, j, i] ** 2; a += v * v * w; b += v * w; c += w; d += v * Q[k, j, i] * w; g += Q[k, j, i] * w
        D = a * c - b * b; f = (d * c - b * g) / D; u = (a * g - b * d) / D; F[k] = f; Z[k] = (Q[k] - f * P - u) / sg[k]
    return Z, F


class Img:
    """One image: background, star shape, tie to Gaia, zero point (Gaia G)."""
    def __init__(s, v, ra, de, half):
        s.v, s.jd = v, v['jd']; s.a, s.w, s.gain = pixels(v, ra, de, half); ny, nx = s.a.shape; s.bad = ~np.isfinite(s.a) | (s.a > 55000) | ((s.a <= 0) & (v['archive'] == 'G96')); s.a = np.where(np.isfinite(s.a), s.a, np.nanmedian(s.a))
        if min(nx, ny) < 80: raise IOError('small cutout')
        s.bg = median_filter(s.a[::3, ::3], 15, mode='nearest').repeat(3, 0).repeat(3, 1)[:ny, :nx]; d = s.a - s.bg; g = d[~s.bad]; s.sd = 1.4826 * np.median(abs(g - np.median(g))); s.d = d - np.median(g[abs(g) < 3 * s.sd]); s.d[s.bad] = 0; s.G = G = gaia(round(ra, 2), round(de, 2), half * 1.5 / 3600 + .02); s.scale = float(np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix))) * 3600)
        yr = (s.jd - 2457389.) / 365.25; s.gr, s.gd = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])), G[:, 1] + G[:, 3] * yr / 3.6e6; X, Y = s.w.all_world2pix(s.gr, s.gd, 0); g = G[:, 4]; T = cKDTree(np.c_[X, Y]); br = 14.8 if v['archive'] == 'G96' else 16.8
        k = [i for i in np.where((X > H + 3) & (X < nx - H - 4) & (Y > H + 3) & (Y < ny - H - 4) & (g > br) & (g < 19.6) & (G[:, 6] < 1.4))[0] if all(j == i or g[j] > g[i] + 3.5 for j in T.query_ball_point([X[i], Y[i]], 9))]; k = sorted(k, key=lambda i: g[i])[:45]; st = []
        for i in k:
            u, t = int(round(X[i])), int(round(Y[i])); q = s.d[t - H:t + H + 1, u - H:u + H + 1]
            if not s.bad[t - H:t + H + 1, u - H:u + H + 1].any(): st.append((i, q, X[i] - u, Y[i] - t))
        if len(st) < 6: raise IOError(f'{len(st)} stars')
        def pack(L): Q = np.array([q for _, q, _, _ in L]); return Q, np.array([q[2] for q in L]), np.array([q[3] for q in L]), np.sqrt(s.sd ** 2 + np.clip(Q, 0, None) / s.gain + (.03 * np.clip(Q, 0, None)) ** 2)
        def res(t, K, L=None):
            Z, F = _resid(np.asarray(t, float), *K); return Z.ravel() if L is None else [(q[0], f, c) for q, f, c in zip(L, F, np.sqrt((Z ** 2).mean((1, 2))))]
        t = np.r_[2.2, 3., 0., 0., 0., 0.]
        for _ in range(3):
            if len(st) < 6: raise IOError('few good stars')
            K = pack(st); t = least_squares(res, t, args=(K,), bounds=([.8, 1.3, -.6, -.6, -4, -4], [9, 12, .6, .6, 4, 4]), loss='soft_l1', max_nfev=12).x; o = res(t, K, st); c = np.array([v_[2] for v_ in o]); lim = max(1.6, 2.2 * np.median(c)); st = [q for q, v_ in zip(st, c) if v_ < lim]
        if len(st) < 5: raise IOError('few good stars')
        o = res(t, pack(st), st); s.p, (s.dx, s.dy) = t[:4], t[4:]; s.nst = len(st); m = np.array([g[i] + 2.5 * np.log10(max(f, 1e-9)) for i, f, _ in o]); s.zp = float(np.median(m)); s.zpsd = float(1.4826 * np.median(abs(m - s.zp))); s.fwhm = float(s.p[0] * s.scale); s.maps = {}

    def map(s, wide=1.):
        """Flux of a star at every pixel (source of G 22 = 1), its error, and the usable pixels."""
        if wide not in s.maps:
            p = s.p.copy(); p[0] *= wide; P = psf(ox, oy, p); n = (P * P).sum(); k = 10 ** (-.4 * (s.zp - 22)); F = fftconvolve(s.d, P[::-1, ::-1], mode='same') / n * k; e = s.sd / np.sqrt(n) * k; q = F / e; c = 1.4826 * np.median(abs(q[~s.bad] - np.median(q[~s.bad]))); s.maps[wide] = spline_filter(F, 3).astype('f4'), e * max(c, .9)
        return s.maps[wide]

    def on(s, ra0, de0, E, N, wide=1.):
        """Flux map read at sky offsets E, N (arrays of one shape, arcsec) from (ra0, de0)."""
        F, e = s.map(wide); g = np.array([E.min(), E.max(), N.min(), N.max()]); a, b = [q.ravel() for q in np.meshgrid(np.linspace(g[0], g[1], 7), np.linspace(g[2], g[3], 7))]; x, y = s.w.all_world2pix(*off(ra0, de0, a, b), 0); B = lambda a, b: np.stack([np.ones_like(a), a, b, a * a, a * b, b * b], -1); z = 1 / 100.; c = np.linalg.lstsq(B(a * z, b * z), np.c_[x + s.dx, y + s.dy], rcond=None)[0]
        x, y = [sum(ck * t for ck, t in zip(c[:, i], (1, E * z, N * z, E * E * z * z, E * N * z * z, N * N * z * z))) for i in (0, 1)]
        if not hasattr(s, 'mask'): s.mask = binary_dilation(s.bad, iterations=2) | (uniform_filter(np.pad(s.bad, 40, constant_values=True).astype('f4'), 61)[40:-40, 40:-40] > .08)     # wide margin along chip edges
        ny, nx = s.a.shape; ok = (x > H) & (x < nx - H - 1) & (y > H) & (y < ny - H - 1); f = map_coordinates(F, [y, x], order=3, mode='nearest', prefilter=False); ok &= ~s.mask[np.clip(np.rint(y).astype(int), 0, ny - 1), np.clip(np.rint(x).astype(int), 0, nx - 1)]; return np.where(ok, f, np.nan), e


def load(L, ra, de, half, n=3, log=print):
    def one(v):
        try: return Img(v, ra, de, half)
        except Exception as e: return f"{v['image']}: {repr(e)[:80]}"
    with ThreadPoolExecutor(n) as p: R = list(p.map(one, L))
    return [r for r in R if not isinstance(r, str)], [r for r in R if isinstance(r, str)]


def combine(I, place, E, N, wide=1., static=None):
    """Weighted mean over images, each less the light that is always there (static(img): map, nan where a star is). place(img) -> ra, de of offset 0. A value 4.5 sigma above the median of 3 or more is dropped."""
    A = []; B = []
    for m in I: f, e = m.on(*place(m), E, N, wide); A.append(f if static is None else f - static(m)); B.append(e)
    A = np.array(A); B = np.array(B).reshape((-1,) + (1,) * E.ndim); V = np.where(np.isfinite(A), 1 / B ** 2, 0)
    if len(I) >= 3: V = np.where((A - np.nanmedian(A, 0)) / B > 4.5, 0, V)
    A = np.nan_to_num(A); w = V.sum(0); return (A * V).sum(0) / np.maximum(w, 1e-30), np.where(w > 0, 1 / np.sqrt(np.maximum(w, 1e-30)), np.nan), A, V
