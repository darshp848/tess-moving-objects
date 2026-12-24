"""Session G, peak p2 of S13 1-3: own measurement of DECam pixels from the Legacy Surveys viewer.
Downloads go through worker E's pix.lst / pix.ccd (I/O only). The S/N map, the source fit and the tie to Gaia DR3 are separate code.
"""
import sys, os, io, csv, json, time, warnings, numpy as np, requests
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b')
import pix, archives as A
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
W = '/root/work/g_p2/'; pix.D = W + 'img/'; PS = 0.2627
_L = {}


def lst(ra, de):
    k = (round(ra, 3), round(de, 3))
    if k not in _L:
        f = W + 'lst_%.3f_%.3f.json' % k
        if os.path.exists(f): _L[k] = json.load(open(f))
        else: _L[k] = {i: list(v) for i, v in pix.lst(ra, de).items()}; json.dump(_L[k], open(f, 'w'))
    return _L[k]


def same(i, im):
    a, b = A.decam_sec(i), A.decam_sec(im); return a[0] == b[0] and abs(a[1] - b[1]) < 5


def night(i):
    """Night label: UT date, moved back a day for times before 12 h UT is not needed at CTIO (nights run 23 h to 10 h UT)."""
    d, s = A.decam_sec(i); return str(int(d) - 1) if s > 20 * 3600 else d


def star_sigma(a):
    """Median Gaussian sigma (px) of bright unsaturated isolated stars, own fit, from the middle of the CCD."""
    b = np.array(a[600:2600, 300:1700], float); b -= np.nanmedian(b); g = gaussian_filter(np.nan_to_num(b), 1.5); sd = 1.4826 * np.median(abs(g - np.median(g)))
    pk = np.argwhere((g == maximum_filter(g, 31)) & (g > 60 * sd) & (g < 1500 * sd)); s = []
    for y, x in pk[:300]:
        if 10 < y < b.shape[0] - 10 and 10 < x < b.shape[1] - 10:
            r = gfit(b[y - 9:y + 10, x - 9:x + 10], 9, 9, 1.8, 1.)
            if r is not None and .5 < r['sig'] < 6 and r['sn'] > 30: s.append(r['sig'])
    return float(np.median(s)) if len(s) >= 5 else float('nan'), len(s)


def gfit(q, x, y, sig0, noise, n=7):
    """Round Gaussian with free width on a plane: returns x, y, sig, flux, S/N of the amplitude, errors."""
    xi, yi = int(round(x)), int(round(y))
    if yi - n < 0 or xi - n < 0 or yi + n + 1 > q.shape[0] or xi + n + 1 > q.shape[1]: return None
    b = np.array(q[yi - n:yi + n + 1, xi - n:xi + n + 1], float)
    if not np.isfinite(b).all(): return None
    yy, xx = np.indices(b.shape); yy = yy + yi - n; xx = xx + xi - n
    f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / p[3]**2) + p[4] + p[5] * (xx - x) + p[6] * (yy - y) - b) / noise).ravel()
    m = np.median(b); r = least_squares(f, [b[n - 1:n + 2, n - 1:n + 2].max() - m, x, y, sig0, m, 0, 0], bounds=([0, x - 3, y - 3, .3, -np.inf, -np.inf, -np.inf], [np.inf, x + 3, y + 3, 8, np.inf, np.inf, np.inf]))
    try: C = np.linalg.inv(r.jac.T @ r.jac)
    except np.linalg.LinAlgError: return None
    p = r.x; e = np.sqrt(np.diag(C)); return dict(x=p[1], y=p[2], sig=p[3], amp=p[0], flux=2 * np.pi * p[0] * p[3]**2, sn=p[0] / e[0], ex=e[1], ey=e[2], chi=2 * r.cost / (b.size - 7))


class Img:
    """One CCD: S/N map for point sources in a cutout around (ra, de)."""
    def __init__(self, layer, ccd, ra, de, half, sig=None):
        a, w, hd = pix.ccd(layer, ccd); self.a, self.w, self.hd, self.layer, self.ccd = a, w, hd, layer, ccd
        if sig is None:
            f = W + 'sig_%s.json' % ccd
            if os.path.exists(f): sig, ns = json.load(open(f))
            else: sig, ns = star_sigma(a); json.dump([sig, ns], open(f, 'w'))
            if not np.isfinite(sig): sig = 1.7
        self.sig = sig; x, y = map(float, w.all_world2pix(ra, de, 0)); xi, yi = int(round(x)), int(round(y)); self.x0, self.y0 = max(0, xi - half), max(0, yi - half)
        s = np.array(a[self.y0:yi + half + 1, self.x0:xi + half + 1], float); self.ok = min(s.shape, default=0) >= 30
        if not self.ok: return
        bad = ~np.isfinite(s) | (s == 0); med = np.median(s[~bad]) if (~bad).any() else 0.; s = np.where(bad, med, s)
        bg = gaussian_filter(np.clip(s, med - 5 * 1.4826 * np.median(abs(s - med)), med + 5 * 1.4826 * np.median(abs(s - med))), 25)   # slow background, bright things clipped
        self.s = s - bg; self.bad = bad; g = gaussian_filter(self.s, sig); self.nsm = 1.4826 * np.median(abs(g[~bad] - np.median(g[~bad]))); self.G = (g - np.median(g[~bad])) / self.nsm
        self.pixnoise = 1.4826 * np.median(abs(self.s[~bad] - np.median(self.s[~bad]))); yy, xx = np.indices(s.shape); self.R, self.Dc = w.all_pix2world(xx + self.x0, yy + self.y0, 0)

    def zp(self):
        for k in ('MAGZERO', 'MAGZPT'):
            if k in self.hd: return float(self.hd[k]), k
        return None, None

    def depth5(self):
        """5 sigma point-source magnitude from the smoothed-map noise: a star of flux F gives F / (4 pi sig^2) in the smoothed map."""
        z, k = self.zp(); t = float(self.hd.get('EXPTIME', 0) or 0)
        if z is None: return None
        f5 = 5 * self.nsm * 4 * np.pi * self.sig**2; return float(z - 2.5 * np.log10(f5 / (t if k == 'MAGZERO' and t > 0 else 1)))

    def at(self, ra, de, rad=.6):
        """Highest S/N within rad arcsec of a place, and the masked share there."""
        cd = np.cos(np.radians(de)); d = np.hypot((self.R - ra) * cd, self.Dc - de) * 3600; m = d < rad
        if not m.any(): return None
        return float(self.G[m].max()), float(self.bad[m].mean())

    def peaks(self, thr=5.):
        pk = (self.G == maximum_filter(self.G, 7)) & (self.G >= thr); o = []
        for y, x in zip(*np.where(pk)):
            if self.bad[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any(): continue
            o.append((int(x), int(y), float(self.G[y, x]), float(self.R[y, x]), float(self.Dc[y, x])))
        return o

    def fit(self, x, y):
        r = gfit(self.s, x, y, self.sig, self.pixnoise)
        if r is None: return None
        ra, de = self.w.all_pix2world(r['x'] + self.x0, r['y'] + self.y0, 0); r.update(ra=float(ra), dec=float(de), width_ratio=r['sig'] / self.sig); return r


def gaia(ra, de, rad, epoch):
    """Gaia DR3 stars within rad deg, moved to the Julian epoch (year) with their proper motions."""
    f = W + 'gaia_%.4f_%.4f_%.3f.csv' % (ra, de, rad)
    if not os.path.exists(f):
        q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{rad})) AND phot_g_mean_mag<20.7"
        for i in range(5):
            try:
                r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=(15, 90), headers={'User-Agent': 'python-requests'})
                if r.ok and r.text.startswith('ra,'): open(f, 'w').write(r.text); break
            except requests.RequestException: pass
            time.sleep(3 + 3 * i)
        else: raise RuntimeError('Gaia: no answer')
    o = []
    for x in csv.DictReader(open(f)):
        pa, pd = float(x['pmra'] or 0), float(x['pmdec'] or 0); dt = epoch - 2016.0; d = float(x['dec']) + pd * dt / 3.6e6; o.append((float(x['ra']) + pa * dt / 3.6e6 / np.cos(np.radians(d)), d, float(x['phot_g_mean_mag']), x['pmra'] != ''))
    return np.array(o)


def tie(I, ra, de, epoch, rad=0.05):
    """Offset of the image WCS against Gaia DR3 near the place: fitted stars with S/N > 20 matched within 0.5 arcsec.
    Returns (dE, dN) to ADD to WCS positions (arcsec), scatter per star, number of stars."""
    g = gaia(ra, de, rad, epoch); cd = np.cos(np.radians(de)); D = []
    for r_, d_, m, hp in g:
        x, y = map(float, I.w.all_world2pix(r_, d_, 0)); x -= I.x0; y -= I.y0
        if not (12 < x < I.s.shape[1] - 12 and 12 < y < I.s.shape[0] - 12): continue
        if I.bad[int(y) - 4:int(y) + 5, int(x) - 4:int(x) + 5].any(): continue
        r = I.fit(x, y)
        if r is None or r['sn'] < 20 or not .7 < r['width_ratio'] < 1.3: continue
        e, n = (r_ - r['ra']) * cd * 3600, (d_ - r['dec']) * 3600
        if np.hypot(e, n) < .5: D.append((e, n))
    D = np.array(D)
    if len(D) < 3: return 0., 0., float('nan'), len(D)
    med = np.median(D, 0); sc = 1.4826 * np.median(abs(D - med), 0); return float(med[0]), float(med[1]), float(np.hypot(*sc) / np.sqrt(2)), len(D)


def epoch_year(mjd): return 2000.0 + (mjd - 51544.5) / 365.25


def step1(im, a0, d0, C, log=print, off=(0., 0.), cache={}, thr=5., chi_lim=5.99):
    """Step 1 in image im for an ellipse centred (a0, d0) with covariance C (arcsec^2, E N). off: shift of the centre in arcsec (controls).
    Returns dict with the candidates that pass and the image facts."""
    cd = np.cos(np.radians(d0)); w = np.sqrt(np.linalg.eigvalsh(C)); half = int(min(900, 3 * w[1] / PS + 60 + np.hypot(*off) / PS)); key = (im, round(a0, 5), half)
    if key not in cache:
        L = lst(a0, d0); me = [(i, v) for i, v in L.items() if same(i, im)]
        if not me: cache[key] = None
        else:
            I = Img(me[0][1][0], me[0][1][1], a0, d0, half); ot = []
            for i, v in sorted(L.items()):
                if night(i) == night(im): continue
                try: J = Img(v[0], v[1], a0, d0, half)
                except Exception as e: log('    ', i, 'error', str(e)[:60]); continue
                if J.ok: ot.append((i, v[2], J))
            cache[key] = (I, ot, me[0])
    if cache[key] is None: return None
    I, ot, me = cache[key]; iv = np.linalg.inv(C); out = []; allp = []
    for x, y, sn, ra, de in I.peaks(thr):
        v = np.array([(ra - a0) * cd * 3600 - off[0], (de - d0) * 3600 - off[1]]); q = float(v @ iv @ v)
        if q > chi_lim: continue
        o = [(i, J.at(ra, de)) for i, b, J in ot]; o = [(i, z[0]) for i, z in o if z is not None and z[1] == 0]; mx = max((z for _, z in o), default=np.nan); r = I.fit(x, y)
        rec = dict(E=float(v[0]), N=float(v[1]), chi2=q, sn=sn, ra=ra, dec=de, other_max=float(mx), other_n=len(o), fit=r, x=x, y=y); allp.append(rec)
        if len(o) >= 2 and mx < 3.5 and r is not None and .7 < r['width_ratio'] < 1.3: out.append(rec)
    return dict(I=I, ot=ot, me=me, cand=out, all=allp, half=half)


def midmjd(layer, ccd):
    """Middle of the exposure (UTC MJD), exposure time, seeing, from the viewer's CCD page (start + half the exposure)."""
    import re
    from astropy.time import Time
    f = W + 'page_%s.json' % ccd
    if os.path.exists(f): return json.load(open(f))
    s = A.get('https://www.legacysurvey.org/viewer/ccd/%s/%s.xhtml' % (layer, ccd)).text; t = re.sub(r'<[^>]+>', ' ', s)
    ex = float(re.search(r'exptime ([\d.]+) sec', t).group(1)); ut = re.search(r'(\d{4}-\d\d-\d\d) (\d\d:\d\d:[\d.]+) UT', t); m = Time(ut.group(1) + 'T' + ut.group(2), scale='utc').mjd + ex / 2 / 86400
    fn = re.search(r'image (\S+\.fits\.fz), hdu (\d+)', t); r = dict(mjd=float(m), exptime=ex, file=fn.group(1) if fn else None, hdu=int(fn.group(2)) if fn else None); json.dump(r, open(f, 'w')); return r
