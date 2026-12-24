"""Session F, T3 pixels: DECam CCD images from the Legacy Surveys viewer (layer ls-dr11) at the predicted branch places.
For each branch and exposure: sources of S/N >= 5 in the seeing-smoothed image, S/N at the same sky place in the
exposures of other nights, width against the seeing, the 95% ellipse, and the same count at 50 shifted places.
    pix3.py PEAK [exposure-prefix ...]      -> W/pix_PEAK.json
Rules: results/followup/s0007_1_4_336_1813_rules_F.txt (T3)."""
import sys, os, re, io, gzip, json, pickle, time, warnings, numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, median_filter
warnings.filterwarnings('ignore')
W = '/home/user/w7/'; LAYER = 'ls-dr11'; UA = {'User-Agent': 'python-requests'}; V = 'https://www.legacysurvey.org/viewer/'
LIM = dict(g=23.3, r=22.6, i=22.3, z=22.0, V=22.8)
os.makedirs(W + 'ccd', exist_ok=True); os.makedirs(W + 'lst', exist_ok=True)


def get(url, params=None, timeout=120, tries=5):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, timeout=(15, timeout), headers=UA)
            if r.status_code == 200: return r
            if r.status_code in (404, 500) and k >= 1: return r
        except requests.RequestException: pass
        time.sleep(3 + 3 * k)
    return None


def listing(ra, de):
    """[(ccd name, exposure name c4d_yymmdd_hhmmss, filter)] of the DR11 exposures that hold the place."""
    f = W + f'lst/{ra:.4f}_{de:.4f}.txt'
    if not os.path.exists(f):
        r = get(V + 'exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=LAYER)); open(f, 'w').write(r.text if r is not None and r.status_code == 200 else 'NO ANSWER' if r is None else f'HTTP {r.status_code}')
    t = open(f).read()
    if t.startswith('NO ANSWER') or t.startswith('HTTP'): return None
    return sorted(set(re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})_\w+?_(\w+?)_' % LAYER, t, re.S)))


_c = {}
def ccd(name):
    if name in _c: return _c[name]
    f = W + f'ccd/{name}.fits'
    if not os.path.exists(f):
        r = get(V + f'image-data/{LAYER}/{name}')
        if r is None or r.status_code != 200: return None
        b = r.content; open(f, 'wb').write(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    h = fits.open(f); a = h[-1].data.astype('f4'); p = h[0].header; q = h[-1].header
    if len(_c) > 6: _c.pop(next(iter(_c)))
    # the header zero point already holds the exposure time; smap() removes the exposure term again; -0.10 from 183 NSC stars
    _c[name] = (a, WCS(q), dict(zp=(p.get('MAGZERO') or np.nan) - 0.10 + 2.5 * np.log10(p.get('EXPTIME') or 1), fwhm=float(q.get('FWHM') or 4.5), mjd=float(p.get('MJD-OBS') or 0) + float(p.get('EXPTIME') or 0) / 172800, exptime=p.get('EXPTIME'), filt=str(p.get('FILTER'))[:2].strip()))
    return _c[name]


def smap(name, ra, de, half):
    """S/N map of the smoothed image around a sky place. None if the place is off the CCD."""
    c = ccd(name)
    if c is None: return None
    a, w, m = c; x, y = map(float, w.all_world2pix(ra, de, 0)); x, y = int(round(x)), int(round(y))
    if not (5 < x < a.shape[1] - 5 and 5 < y < a.shape[0] - 5): return None
    y0, x0 = max(0, y - half), max(0, x - half); s = np.array(a[y0:y + half + 1, x0:x + half + 1], 'f8'); bad = ~np.isfinite(s) | (s == 0); s[bad] = np.nan
    bg = median_filter(np.where(bad, np.nanmedian(s), s)[::4, ::4], 25); s = np.where(bad, 0, s - np.kron(bg, np.ones((4, 4)))[:s.shape[0], :s.shape[1]]) if s.shape[0] % 4 == 0 and s.shape[1] % 4 == 0 else np.where(bad, 0, s - np.repeat(np.repeat(bg, 4, 0), 4, 1)[:s.shape[0], :s.shape[1]])
    sig = m['fwhm'] / 2.355; G = gaussian_filter(s, sig); g = G[~bad]; sd = 1.4826 * np.median(np.abs(g - np.median(g))); yy, xx = np.indices(s.shape); R, D = w.all_pix2world(xx + x0, yy + y0, 0)
    m = dict(m, zp=m['zp'] - 2.5 * np.log10(m['exptime'] or 1)); d5 = m['zp'] - 2.5 * np.log10(5 * sd * 4 * np.pi * sig**2)
    return dict(sn=(G - np.median(g)) / sd, R=R, D=D, im=s, bad=bad, sd=sd, sig=sig, d5=float(d5), meta=m, x0=x0, y0=y0, w=w)


def at(q, ra, de, rad=0.7):
    """highest S/N within rad arcsec of a sky place in map q; None if not covered."""
    x, y = q['w'].all_world2pix(ra, de, 0); x, y = int(round(float(x))) - q['x0'], int(round(float(y))) - q['y0']; k = int(np.ceil(rad / 0.263))
    if not (k <= x < q['sn'].shape[1] - k and k <= y < q['sn'].shape[0] - k): return None
    if q['bad'][y - k:y + k + 1, x - k:x + k + 1].mean() > .3: return None
    return float(q['sn'][y - k:y + k + 1, x - k:x + k + 1].max())


def width(q, a, b):
    """FWHM (px) of the source at array index a, b from a Gaussian-weighted second moment of the unsmoothed image."""
    k = 7
    if not (k <= a < q['im'].shape[0] - k and k <= b < q['im'].shape[1] - k): return np.nan
    s = q['im'][a - k:a + k + 1, b - k:b + k + 1]; yy, xx = np.indices(s.shape) - k; sg = q['sig']; cy = cx = 0.; v = sg * sg
    for _ in range(6):
        wt = np.exp(-((yy - cy)**2 + (xx - cx)**2) / (2 * 2 * sg * sg)) * s; t = wt.sum()
        if t <= 0: return np.nan
        cy, cx = (wt * yy).sum() / t, (wt * xx).sum() / t; m2 = (wt * ((yy - cy)**2 + (xx - cx)**2)).sum() / t / 2
    # weight of variance 2 sg^2: measured m2 = v * 2sg^2 / (v + 2sg^2)
    if m2 <= 0 or m2 >= 2 * sg * sg: return np.nan
    v = m2 * 2 * sg * sg / (2 * sg * sg - m2); return float(2.355 * np.sqrt(v))


def one(r, half=1200, nshift=50, seed=1):
    """One branch place in one exposure. Returns a dict for the json."""
    L = listing(r['ra'], r['dec']); k = r['exposure'][:17]; out = dict(branch=r['branch'], exposure=k, mjd=r['mjd_mid'], filter=r['filter'])
    if L is None: return dict(out, status='list not answered')
    me = [l for l in L if l[1] == k]
    if not me: return dict(out, status='place not on a CCD of this exposure in DR11', listed=[l[1] for l in L])
    q = smap(me[0][0], r['ra'], r['dec'], half)
    if q is None: return dict(out, status='image not served or place at the edge')
    f = q['meta']['filt'][:1]; out.update(ccd=me[0][0], depth5=round(q['d5'], 2), fwhm_px=q['meta']['fwhm'], mjd_mid_header=round(q['meta']['mjd'], 5), counts=bool(q['d5'] >= LIM.get(f, 99)))
    ot = []
    for l in L:
        if l[1][4:10] == k[4:10]: continue
        o = smap(l[0], r['ra'], r['dec'], half)
        if o is not None: ot.append((l[1], l[2], o))
    out['other_nights'] = [(n, fl, round(o['d5'], 2)) for n, fl, o in ot]
    c = np.cos(np.radians(r['dec'])); sn = q['sn']; pk = (sn == maximum_filter(sn, 9)) & (sn >= 5) & ~q['bad']; iv = np.linalg.inv(np.array(r['cov'])); P = []
    for a, b in zip(*np.where(pk)):
        ra, de = float(q['R'][a, b]), float(q['D'][a, b]); v = [x for x in (at(o, ra, de) for _, _, o in ot) if x is not None]; wd = width(q, a, b)
        P.append(dict(E=round((ra - r['ra']) * c * 3600, 2), N=round((de - r['dec']) * 3600, 2), sn=round(float(sn[a, b]), 1), others_max=round(max(v), 1) if v else None, others_n=len(v), fwhm_ratio=round(wd / q['meta']['fwhm'], 2) if np.isfinite(wd) else None, ra=ra, dec=de,
                      mag=round(float(q['meta']['zp'] - 2.5 * np.log10(max(sn[a, b] * q['sd'], 1e-9) * 4 * np.pi * q['sig']**2)), 2)))
    good = lambda p: p['others_n'] >= 2 and p['others_max'] < 3.5 and p['fwhm_ratio'] is not None and 0.7 <= p['fwhm_ratio'] <= 1.3
    chi = lambda p, o=(0, 0): float(np.array([p['E'] - o[0], p['N'] - o[1]]) @ iv @ np.array([p['E'] - o[0], p['N'] - o[1]]))
    tr = [p for p in P if good(p)]; rng = np.random.default_rng(seed); cnt = 0; n = 0; offs = []
    while n < nshift:
        o = rng.uniform(-300, 300, 2)
        if not 80 <= np.hypot(*o) <= 300: continue
        n += 1; h = [p for p in tr if chi(p, o) < 5.99]; cnt += bool(h); offs.append((round(float(o[0]), 1), round(float(o[1]), 1), len(h)))
    for p in P: p['chi2'] = round(chi(p), 2)
    out.update(status='ok', peaks_sn5=len(P), transient_starlike=len(tr), inside=[p for p in P if p['chi2'] < 5.99], candidates=[p for p in tr if p['chi2'] < 5.99], shifted_with_candidate=cnt, shifted_n=nshift, shifts=offs, all_transients=tr,
               centre_sn=round(float(at(q, r['ra'], r['dec'], 1.0) or 0), 1))
    return out


if __name__ == '__main__':
    pk = sys.argv[1]; pre = sys.argv[2:]; S, P, rows = pickle.load(open(W + f'pred_{pk}.pkl', 'rb')); fn = W + f'pix_{pk}.json'; res = json.load(open(fn)) if os.path.exists(fn) else {}
    for r in rows:
        key = r['branch'] + '|' + r['exposure'][:17]
        if key in res or (pre and not any(r['exposure'].startswith(p) for p in pre)) or r['exptime'] < 25: continue
        t0 = time.time(); o = one(r); res[key] = o; json.dump(res, open(fn, 'w'))
        print(key, r['filter'], r['exptime'], o['status'], {k: o.get(k) for k in ('ccd', 'depth5', 'counts', 'peaks_sn5', 'transient_starlike', 'shifted_with_candidate', 'centre_sn')}, 'others', o.get('other_nights'), round(time.time() - t0), 's', flush=True)
        for p in o.get('inside', []): print('     inside 95%:', {k: p[k] for k in ('E', 'N', 'sn', 'others_max', 'others_n', 'fwhm_ratio', 'mag', 'chi2')}, 'RA %.5f Dec %.5f' % (p['ra'], p['dec']), flush=True)
