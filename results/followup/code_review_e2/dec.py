"""Reviewer's DECam pixel code: whole CCD from the Legacy Surveys viewer, Gaia DR3 star tie, matched-filter S/N, Gaussian fit."""
import os, sys, gzip, time, json, io, csv, warnings, numpy as np, requests
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, maximum_filter; from scipy.optimize import least_squares
warnings.filterwarnings('ignore'); D = '/root/work/rev2/dec/'; S = requests.Session(); S.headers['User-Agent'] = 'astro-review-client'
def http(u, p=None, t=120):
    for a in range(4):
        try:
            r = S.get(u, params=p, timeout=(10, t))
            if r.status_code == 200: return r
            err = r.status_code
        except Exception as e: err = str(e)[:80]
        time.sleep(4 * (a + 1))
    raise RuntimeError(f'{u} {err}')
def ccd(layer, c):
    f = D + f'{layer}_{c}.fits'
    if not os.path.exists(f):
        b = http(f'https://www.legacysurvey.org/viewer/image-data/{layer}/{c}').content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        if b[:6] != b'SIMPLE': raise RuntimeError('no image ' + repr(b[:60]))
        open(f, 'wb').write(b)
    h = fits.open(f); return np.array(h[-1].data, float), WCS(h[-1].header), h[0].header, h[-1].header
def gaia(ra, de, rad=0.06):
    f = D + f'gaia_{ra:.4f}_{de:.4f}.csv'
    if not os.path.exists(f):
        q = f"SELECT ra,dec,phot_g_mean_mag,pmra,pmdec,ref_epoch FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{rad})) AND phot_g_mean_mag<20.5"
        t = http('https://gea.esac.esa.int/tap-server/tap/sync', dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q)).text; open(f, 'w').write(t)   # review 2: write only after success
    return [{k: (float(v) if v not in ('', 'null') else 0.) for k, v in r.items()} for r in csv.DictReader(open(f))]
def gfit(q, x, y, sig=None, n=6):
    """Gaussian fit near (x, y): returns x, y, amp, sigma, bg and errors"""
    xi, yi = int(round(x)), int(round(y)); b = q[yi - n:yi + n + 1, xi - n:xi + n + 1]
    if b.shape != (2 * n + 1, 2 * n + 1) or not np.isfinite(b).all(): return None
    yy, xx = np.indices(b.shape); xx = xx + xi - n; yy = yy + yi - n; free = sig is None
    f = lambda p: (p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / (p[4] if free else sig)**2) + p[3] - b).ravel()
    p0 = [b[n - 1:n + 2, n - 1:n + 2].max() - np.median(b), x, y, np.median(b)] + ([2.0] if free else [])
    r = least_squares(f, p0); return r.x, r
class Im:
    def __init__(s, layer, c):
        s.a, s.w, s.ph, s.h = ccd(layer, c); s.name = f'{layer} {c}'; s.exp = s.ph.get('EXPTIME'); s.zp = s.ph.get('MAGZERO') or float('nan'); s.mjd = s.ph.get('MJD-OBS') + s.exp / 2 / 86400; s.band = str(s.ph.get('FILTER'))[:1]
    def xy(s, ra, de): x, y = s.w.all_world2pix(ra, de, 0); return float(x), float(y)
    def box(s, x, y, half=250):
        x0 = max(0, int(x) - half); y0 = max(0, int(y) - half); b = s.a[y0:int(y) + half + 1, x0:int(x) + half + 1].copy(); return b, x0, y0
    def stars(s, x, y, half=700):
        """isolated bright stars near (x, y): Gaussian sigma, centroid"""
        b, x0, y0 = s.box(x, y, half); bad = ~np.isfinite(b) | (b == 0); med = np.median(b[~bad]); b = np.where(bad, med, b) - med; G = gaussian_filter(b, 1.5); sd = 1.48 * np.median(abs(G)); pk = np.argwhere((G == maximum_filter(G, 21)) & (G > 60 * sd)); out = []
        sat = s.h.get('SATURATE', 5e4)
        for yy, xx in pk:
            if b[yy, xx] + med > 0.6 * sat: continue
            r = gfit(b, xx, yy)
            if r is None: continue
            p = r[0]
            if 0.8 < abs(p[4]) < 4 and abs(p[1] - xx) < 2 and abs(p[2] - yy) < 2: out.append((p[1] + x0, p[2] + y0, p[0] * 2 * np.pi * p[4]**2, abs(p[4])))
        return np.array(out)
    def tie(s, x, y, verbose=False):
        """offset (arcsec E, N) of the image WCS against Gaia DR3 at the epoch; star sigma (px)"""
        st = s.stars(x, y); ra0, de0 = s.w.all_pix2world(x, y, 0); g = gaia(float(ra0), float(de0)); ep = 2000 + (s.mjd - 51544.5) / 365.25; d = []
        if len(st) == 0: return 0, 0, 2.0, 0, 0
        sr, sd_ = s.w.all_pix2world(st[:, 0], st[:, 1], 0); c = np.cos(np.radians(de0))
        for q in g:
            gr = q['ra'] + q['pmra'] * (ep - q['ref_epoch']) / 3.6e6 / c; gd = q['dec'] + q['pmdec'] * (ep - q['ref_epoch']) / 3.6e6; dx = (sr - gr) * c * 3600; dy = (sd_ - gd) * 3600; k = np.argmin(np.hypot(dx, dy))
            if np.hypot(dx[k], dy[k]) < 0.5: d.append((dx[k], dy[k], st[k, 3], q['phot_g_mean_mag'], st[k, 2]))
        d = np.array(d); s.sig = float(np.median(st[:, 3]))
        if len(d) < 3: return 0, 0, s.sig, len(d), 0
        s.off = (float(np.median(d[:, 0])), float(np.median(d[:, 1]))); s.offerr = float(1.48 * np.median(np.hypot(d[:, 0] - s.off[0], d[:, 1] - s.off[1])) / np.sqrt(len(d)))
        return s.off[0], s.off[1], s.sig, len(d), s.offerr
    def sn(s, x, y, half=120, sig=None):
        """matched-filter S/N map of a box round (x, y); returns map, origin, bad mask, flux scale"""
        sig = sig or s.sig; b, x0, y0 = s.box(x, y, half); bad = ~np.isfinite(b) | (b == 0); med = np.median(b[~bad]); b = np.where(bad, med, b) - med; G = gaussian_filter(b, sig); m = np.median(G[~bad]); sd = 1.48 * np.median(abs(G[~bad] - m)); return (G - m) / sd, x0, y0, bad, b, sd
    def measure(s, ra, de, rad_as=1.0, label=''):
        """best peak within rad_as of (ra, de): S/N, position (tied to Gaia), mag, width ratio"""
        x, y = s.xy(ra, de); ny, nx = s.a.shape
        if not (8 < x < nx - 8 and 8 < y < ny - 8): return dict(on=False, x=x, y=y, nx=nx, ny=ny)
        if not hasattr(s, 'off'): s.tie(x, y)
        off = getattr(s, 'off', (0, 0)); c = np.cos(np.radians(de)); ra_i = ra + off[0] / 3600 / c; de_i = de + off[1] / 3600; x, y = s.xy(ra_i, de_i)   # place in the image's own WCS
        M, x0, y0, bad, b, sd = s.sn(x, y); iy, ix = np.indices(M.shape); d = np.hypot(ix + x0 - x, iy + y0 - y) * 0.2626; sel = d < rad_as; at = float(M[int(round(y - y0)), int(round(x - x0))])
        k = np.argmax(np.where(sel, M, -99)); py, px = np.unravel_index(k, M.shape); out = dict(on=True, x=x, y=y, sn_at=at, sn_peak=float(M[py, px]), masked=float(bad[sel].mean()), sigma_stars=s.sig, tie=off, ntie=None)
        r = gfit(b, px, py)
        if r is not None:
            p = r[0]; fr, fd = s.w.all_pix2world(p[1] + x0, p[2] + y0, 0); fr = float(fr) - off[0] / 3600 / c; fd = float(fd) - off[1] / 3600
            flux = p[0] * 2 * np.pi * p[4]**2; r2 = gfit(b, px, py, sig=s.sig); f2 = r2[0][0] * 2 * np.pi * s.sig**2 if r2 else np.nan
            out.update(ra=fr, dec=fd, dE=(fr - ra) * c * 3600, dN=(fd - de) * 3600, width_ratio=abs(p[4]) / s.sig, mag_free=s.zp - 2.5 * np.log10(flux) if flux > 0 else None, mag=s.zp - 2.5 * np.log10(f2) if f2 > 0 else None)
        # 5-sigma depth: matched filter noise -> flux
        out['depth5'] = s.zp - 2.5 * np.log10(5 * sd * 4 * np.pi * s.sig**2); out['sn_flux'] = (f2 / (sd * 4 * np.pi * s.sig**2)) if r is not None and r2 else None
        return out
def exposures(ra, de):
    import re; o = {}
    for y in ('ls-dr11', 'ls-dr10'):
        try: t = http('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=y), 60).text
        except Exception as e: print('  list failed', y, e); continue
        for c, b, i in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) .*?(c4d_\d{6}_\d{6})' % y, t): o.setdefault(i, (y, c, b))
    return o
def others(ra, de, night, maxn=4, rad=0.6):
    """S/N at a fixed place on images of other nights (at most maxn, same band first is not required)"""
    L = exposures(ra, de); out = []
    for i, (y, c, b) in sorted(L.items()):
        if i[4:10] == night or len(out) >= maxn: continue
        try:
            im = Im(y, c); m = im.measure(ra, de, rad)
            if m['on']: out.append((i, b, round(m['sn_peak'], 1), round(m['sn_at'], 1), round(m['depth5'], 2)))
            os.remove(D + f'{y}_{c}.fits')
        except Exception as e: out.append((i, b, 'error ' + str(e)[:50]))
    return out, len(L)
