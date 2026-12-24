"""DECam single exposures through the Legacy Surveys viewer: sources at a predicted place, by a rule fixed beforehand.

test(name, ccd, layer, ra, dec, cov, ...) implements items a) to e) of the rules file s0003_1_3_374_1776_rules_F.txt.
"""
import sys, io, re, gzip, json, time, os, numpy as np, requests
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares
import warnings; warnings.filterwarnings('ignore')
W = Path(os.environ.get('S3WORK', '/home/user/s3work')); CC = W / 'ccd'; CC.mkdir(exist_ok=True)
H = {'User-Agent': 'research-client/1.0'}
def get(url, params=None, timeout=120, tries=4, **k):
    for a in range(tries):
        try:
            r = requests.get(url, params=params, headers=H, timeout=(10, timeout), **k)
            if r.ok or r.status_code in (404, 500): return r
        except requests.RequestException: pass
        time.sleep(2 + 3 * a)
    raise RuntimeError('no answer ' + url)
def ccd(name, layer='ls-dr10'):
    """Image, mask (True = bad), WCS and primary header of one CCD. Cached on disk."""
    f = CC / f'{layer}_{name}.fits'; g = CC / f'{layer}_{name}_dq.fits'
    for p, kind in ((f, 'image-data'), (g, 'dq-data')):
        if not p.exists():
            b = get(f'https://www.legacysurvey.org/viewer/{kind}/{layer}/{name}').content; p.write_bytes(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    h = fits.open(f); d = fits.open(g)[-1].data
    return np.array(h[-1].data, float), d != 0, WCS(h[-1].header), h[0].header
def exposures(ra, de, layer='ls-dr10'):
    t = get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer), timeout=60)
    if t.status_code != 200: return []
    rows = re.findall(r'/viewer/ccd/%s/([\w-]+)\.xhtml[^>]*>(\w+) (\w+) (\d+) (\w+)</a>, ([\d.]+) sec.*?\(([^ ]+) \[(\d+)\]\).*?MJD ([\d.]+)\)' % re.escape(layer), t.text, re.S)
    return [dict(ccd=q[0], filt=q[2], exptime=float(q[5]), file=q[6].split('/')[-1][:17], mjd=float(q[8])) for q in rows]
def catalog(ra, de, rad):
    """Legacy Surveys DR10 tractor sources in a box of half-size rad (deg), from NOIRLab Data Lab."""
    c = np.cos(np.radians(de)); q = f"SELECT ra,dec,type,mag_g,mag_r,mag_i,mag_z FROM ls_dr10.tractor WHERE ra BETWEEN {ra - rad / c} AND {ra + rad / c} AND dec BETWEEN {de - rad} AND {de + rad}"
    for a in range(4):
        try:
            r = requests.post('https://datalab.noirlab.edu/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), headers=H, timeout=(10, 120))
            if r.ok and r.text.startswith('ra,dec'):
                out = []
                for l in r.text.strip().split('\n')[1:]:
                    v = l.split(','); out.append((float(v[0]), float(v[1]), v[2]) + tuple(float(x) if x not in ('', 'nan', 'NaN', 'Infinity', 'inf') else np.nan for x in v[3:7]))
                return out
        except requests.RequestException: pass
        time.sleep(3 + 3 * a)
    return None
def cut(name, layer, ra, de, half):
    """Smoothed S/N map around a place. Returns dict or None when the place is off the chip."""
    f = CC / f'cut_{layer}_{name}_{ra:.5f}_{de:.5f}_{half}.npz'
    if f.exists(): return dict(np.load(f))
    a, bad, w, h0 = ccd(name, layer); x, y = [int(round(float(v))) for v in w.all_world2pix(ra, de, 0)]
    if not (0 <= x < a.shape[1] and 0 <= y < a.shape[0]): return None
    y0, x0 = max(0, y - half), max(0, x - half); s = a[y0:y + half + 1, x0:x + half + 1]; b = bad[y0:y + half + 1, x0:x + half + 1] | ~np.isfinite(s) | (s == 0)
    if min(s.shape) < 40 or b.mean() > .6: return None
    s = np.where(b, 0, s - np.median(s[~b])); fw = float(np.clip(h0.get('FWHM') or 4.5, 2.8, 8.)); sg = fw / 2.355
    G = gaussian_filter(s, sg) ; Gw = gaussian_filter((~b).astype(float), sg); G = np.where(Gw > .7, G / np.maximum(Gw, .7), 0)
    ok = Gw > .7; sd = 1.4826 * np.median(np.abs(G[ok] - np.median(G[ok]))); yy, xx = np.indices(s.shape); r, d = w.all_pix2world(xx + x0, yy + y0, 0)
    out = dict(sn=(G / sd).astype('f4'), ok=ok, ra=r, dec=d, im=s.astype('f4'), bad=b, sd=sd, sg=sg, zp=float(h0.get('MAGZERO') or np.nan), exptime=float(h0.get('EXPTIME') or np.nan), mjd=float(h0.get('MJD-OBS') or np.nan), x0=x0, y0=y0)
    np.savez_compressed(f, **out); return out
def mag(c, snv):
    """AB magnitude from a smoothed peak value, with the Community Pipeline zero point (MAGZERO, about 0.1 mag)."""
    return c['zp'] - 2.5 * np.log10(max(snv * c['sd'], 1e-9) * 4 * np.pi * c['sg']**2)
def depth5(c): return float(c['zp'] - 2.5 * np.log10(5 * c['sd'] * 4 * np.pi * c['sg']**2))
def width(c, a, b):
    """Gaussian width (sigma, px) fitted to the unsmoothed pixels around peak (a, b); also the fitted centre."""
    r = 6; im = c['im']
    if a < r or b < r or a >= im.shape[0] - r or b >= im.shape[1] - r: return np.nan, a, b
    s = im[a - r:a + r + 1, b - r:b + r + 1]; g = ~c['bad'][a - r:a + r + 1, b - r:b + r + 1]; yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    if g.sum() < 100: return np.nan, a, b
    f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / (2 * p[3]**2)) + p[4] - s)[g])
    try: q = least_squares(f, [s.max(), 0, 0, c['sg'], 0], bounds=([0, -3, -3, .5, -np.inf], [np.inf, 3, 3, 8, np.inf])).x
    except Exception: return np.nan, a, b
    return q[3], a + q[2], b + q[1]
def peaks(c, lo=5.):
    sn = c['sn']; m = (sn == maximum_filter(sn, 7)) & (sn >= lo) & c['ok']; return [(a, b) for a, b in zip(*np.where(m))]
def star_width(name, layer, ra, de):
    """Median fitted width of bright isolated sources (S/N 40 to 600) within 700 px."""
    c = cut(name, layer, ra, de, 700)
    if c is None: return np.nan, 0
    w = [width(c, a, b)[0] for a, b in peaks(c, 40) if c['sn'][a, b] < 600]; w = [x for x in w if np.isfinite(x) and .6 < x / c['sg'] < 1.6]
    return (float(np.median(w)) if len(w) >= 5 else np.nan), len(w)
def at(c, ra, de, rad=.6):
    """Highest S/N within rad arcsec of a sky place, or None if not on good pixels."""
    k = np.cos(np.radians(de)); h = np.hypot((c['ra'] - ra) * k, c['dec'] - de) * 3600 < rad
    if not h.any() or not c['ok'][h].all(): return None
    return float(c['sn'][h].max())
def test(image, ra, de, cov, layer='ls-dr10', nother=10, nshift=50, half=None, seed=1, log=print, expo=None):
    """Rule items a) to e) for one exposure. cov: E, N covariance in arcsec^2 (the 0.2 arcsec floor is added here)."""
    cv = np.array(cov) + np.eye(2) * .04; iv = np.linalg.inv(cv); L = expo if expo is not None else exposures(ra, de, layer); me = [q for q in L if q['file'] == image]
    out = dict(image=image, pred=[ra, de], cov=np.round(cv, 3).tolist())
    if not me: out['note'] = 'place not on a chip of this exposure in the viewer list'; return out
    me = me[0]; ext = 2.45 * np.sqrt(np.linalg.eigvalsh(cv).max()); half = half or int(min(420, max(160, 3.2 * ext / .263 + 60))); c = cut(me['ccd'], layer, ra, de, half)
    out.update(ccd=me['ccd'], filt=me['filt'], exptime=me['exptime'], mjd_mid=me['mjd'] + me['exptime'] / 172800)
    if c is None: out['note'] = 'place off the chip or mostly masked'; return out
    k = np.cos(np.radians(de)); E = (c['ra'] - ra) * k * 3600; N = (c['dec'] - de) * 3600; chi = iv[0, 0] * E * E + 2 * iv[0, 1] * E * N + iv[1, 1] * N * N; reg = chi < 5.99
    out['share_good'] = round(float(c['ok'][reg].mean()) if reg.any() else 0., 3); out['depth5'] = round(depth5(c), 2); out['area_sq_arcsec'] = round(float(np.pi * 5.99 * np.sqrt(np.linalg.det(cv))), 1)
    sw, ns = star_width(me['ccd'], layer, ra, de); out['star_width_px'] = round(sw, 2) if np.isfinite(sw) else None; out['stars'] = ns
    others = [q for q in L if abs(q['mjd'] - me['mjd']) > .5]; others.sort(key=lambda q: (q['filt'] != me['filt'], -q['exptime'])); oc = []
    for q in others:
        if len(oc) >= nother: break
        try: o = cut(q['ccd'], layer, ra, de, half + 12)
        except Exception as e: log('   other image failed', q['file'], str(e)[:50]); continue
        if o is not None: oc.append((q['file'], q['filt'], o))
    out['other_images'] = [(n, f, round(depth5(o), 2)) for n, f, o in oc]
    cat = catalog(ra, de, (half + 20) * .263 / 3600); out['catalog'] = None if cat is None else len(cat)
    src = []
    for a, b in peaks(c):
        wd, fa, fb = width(c, a, b); r_, d_ = float(c['ra'][a, b]), float(c['dec'][a, b])
        if np.isfinite(wd):                                  # fitted centre, by linear interpolation of the coordinate grid
            ia, ib = int(np.clip(np.floor(fa), 0, c['ra'].shape[0] - 2)), int(np.clip(np.floor(fb), 0, c['ra'].shape[1] - 2)); ua, ub = fa - ia, fb - ib
            g = lambda M: (1 - ua) * ((1 - ub) * M[ia, ib] + ub * M[ia, ib + 1]) + ua * ((1 - ub) * M[ia + 1, ib] + ub * M[ia + 1, ib + 1]); r_, d_ = float(g(c['ra'])), float(g(c['dec']))
        v = [x for x in (at(o, r_, d_) for _, _, o in oc) if x is not None]
        mean = None
        cs = None if cat is None else min([np.hypot((q[0] - r_) * k, q[1] - d_) * 3600 for q in cat] + [99.])
        e, n = (r_ - ra) * k * 3600, (d_ - de) * 3600
        src.append(dict(ra=r_, dec=d_, E=round(e, 2), N=round(n, 2), chi2=round(float(np.array([e, n]) @ iv @ np.array([e, n])), 2), sn=round(float(c['sn'][a, b]), 1), mag=round(float(mag(c, c['sn'][a, b])), 2), width_ratio=round(wd / sw, 2) if np.isfinite(wd) and np.isfinite(sw) else None,
                        others_max=round(max(v), 1) if v else None, others_n=len(v), catalog_sep=None if cs is None else round(float(cs), 2)))
    def ok(s): return s['others_n'] >= 3 and s['others_max'] < 3.5 and s['width_ratio'] is not None and .7 <= s['width_ratio'] <= 1.4 and (s['catalog_sep'] is None or s['catalog_sep'] > 1.0)
    tr = [s for s in src if ok(s)]; out['sources_5sigma_in_cutout'] = len(src); out['passing_abcd_anywhere'] = len(tr)
    out['in_ellipse_all'] = [s for s in src if s['chi2'] < 5.99]; out['pass'] = [s for s in tr if s['chi2'] < 5.99]
    rng = np.random.default_rng(seed); cnt = 0; n = 0; lim = (half - 10) * .263 - ext; tries = 0
    while n < nshift and tries < 100000:
        tries += 1; o = rng.uniform(-lim, lim, 2)
        if o @ iv @ o < 30: continue
        n += 1; cnt += any((np.array([s['E'], s['N']]) - o) @ iv @ (np.array([s['E'], s['N']]) - o) < 5.99 for s in tr)
    out['shifted_places_passing'] = f'{cnt}/{n}'; out['half_px'] = half
    return out
