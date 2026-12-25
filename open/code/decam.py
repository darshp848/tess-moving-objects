"""Search of single DECam chips (Legacy Surveys viewer, calibrated image and mask) inside the orbit cloud of a TESS peak.
decam.py NO [MAXDAY]  ->  OPEN_WORK/dec/NO.json : every star-like source of S/N >= 5 in the cloud that is not at the same place on other nights,
and the recovery of planted stars (brightness that TESS gives, and 0.7 mag fainter). Rules: open/RULES.md."""
import os, sys, re, json, gzip, time, warnings, threading, numpy as np, requests, cloud
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, binary_dilation
from scipy.optimize import least_squares
import sep
warnings.filterwarnings('ignore'); W = os.environ['OPEN_WORK']; IMG = os.environ.get('IMGDIR', os.environ['S'] + '/img/'); os.makedirs(IMG, exist_ok=True); os.makedirs(W + '/dec', exist_ok=True)
UA = {'User-Agent': 'astro-research-client/1.0'}; LV = 'https://www.legacysurvey.org/viewer/'; BADQ = (1, 3, 4, 5, 6, 7, 8)
COL = dict(g=.5, r=-.2, i=-.4, z=-.5, Y=-.55, N=0)
gate = threading.Semaphore(2)
def get(u, tries=5, **k):
    for i in range(tries):
        try:
            with gate: r = requests.get(u, headers=UA, timeout=(10, 90), **k)
            if r.status_code == 200: return r.content
            e = f'HTTP {r.status_code}'
        except Exception as x: e = repr(x)[:80]
        time.sleep(3 * (i + 1))
    raise RuntimeError(e + ' ' + u[:90])
def chipfile(kind, c):
    f = f'{IMG}{c}.{kind}.fits'
    if not os.path.exists(f):
        b = get(f'{LV}{kind}-data/ls-dr11/{c}'); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        if b[:6] != b'SIMPLE': raise RuntimeError('no image ' + c)
        t = f + f'.{os.getpid()}.{threading.get_ident()}'; open(t, 'wb').write(b); os.replace(t, f)
    return f
def listing(ra, de):
    """Exposures whose chip holds the place: [(chip name, band, mjd, seconds)]"""
    t = get(f'{LV}exposures/', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer='ls-dr11')).decode(); out = []
    for c, b, rest in re.findall(r'/viewer/ccd/ls-dr11/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) (.*?)(?=/viewer/ccd/|\Z)', t, re.S):
        m = re.search(r'MJD ([\d.]+)', rest); s = re.search(r'([\d.]+) sec', rest)
        if m: out.append((c, b, float(m[1]), float(s[1]) if s else 0.))
    return sorted(set(out), key=lambda q: q[2])
class Chip:
    """One chip, background taken off, with a map of matched-filter S/N."""
    def __init__(s, name, zp=None):
        s.name = name
        with ThreadPoolExecutor(2) as p: a, q = p.map(lambda k: chipfile(k, name), ('image', 'dq'))
        h = fits.open(a, memmap=False); s.h = h[0].header; s.h1 = h[-1].header; d = h[-1].data.astype(np.float32).copy(order='C'); s.q = fits.open(q, memmap=False)[-1].data.astype(np.int16); s.w = WCS(s.h1); s.bad = np.isin(s.q, BADQ) | ~np.isfinite(d) | (d == 0); d[s.bad] = 0
        b = sep.Background(d, mask=s.bad, bw=64, bh=64); s.a = d - b.back(); s.a[s.bad] = 0; s.rms = b.globalrms; s.exp = float(s.h.get('EXPTIME', 1)); s.mjd = float(s.h.get('MJD-OBS', 0)) + s.exp / 172800; s.zp = zp
        o = sep.extract(s.a, 8., err=s.rms, mask=s.bad); k = (o['flag'] == 0) & (o['peak'] < 3e4) & (o['peak'] > 15 * s.rms) & (o['a'] / o['b'] < 1.3); r = np.sqrt(o['a'] * o['b']); r = r[k & (r > .9)]
        s.sig = 1.9
        if len(r) >= 8:                                    # width of the stars from fits, not from moments
            m = np.percentile(r, 30); st = o[k & (abs(np.sqrt(o['a'] * o['b']) / m - 1) < .25)][:60]; f = [s.fit(x, y) for x, y in zip(st['x'], st['y'])]; f = [q['sig'] for q in f if q]; s.sig = float(np.median(f)) if f else 1.9
        s.fwhm = s.sig * 2.355 * .262; s.G = gaussian_filter(s.a, s.sig); n = gaussian_filter((~s.bad).astype(np.float32), s.sig); s.G /= np.maximum(n, .3); g = s.G[~s.bad][::37]; med = np.median(g); s.sd = 1.4826 * np.median(abs(g - med)); s.sn = ((s.G - med) / s.sd).astype(np.float32); s.sn[n < .75] = np.nan; del s.G, s.q, n; s.flux1 = 1 / (4 * np.pi * s.sig**2)        # peak of the filtered map of a star of flux 1
    def fit(s, x, y, n=7):
        i, j = int(round(x)), int(round(y)); ny, nx = s.a.shape
        if not (n <= i < nx - n and n <= j < ny - n): return None
        b = s.a[j - n:j + n + 1, i - n:i + n + 1]; ok = ~s.bad[j - n:j + n + 1, i - n:i + n + 1]
        if ok.mean() < .9: return None
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 / p[3]**2 + (yy - p[2])**2 / p[4]**2) / 2) + p[5] - b)[ok]) / s.rms
        try: r = least_squares(f, [max(b[n, n], s.rms), x - i, y - j, 1.8, 1.8, 0], bounds=([0, -3, -3, .5, .5, -np.inf], [np.inf, 3, 3, 9, 9, np.inf]), max_nfev=60)
        except Exception: return None
        p = r.x; return dict(x=i + p[1], y=j + p[2], sig=float(np.sqrt(p[3] * p[4])), ratio=float(max(p[3], p[4]) / min(p[3], p[4])), flux=float(2 * np.pi * p[0] * p[3] * p[4]), chi=float(2 * r.cost / ok.sum()))
    def sky(s, x, y): r = s.w.all_pix2world([[x, y]], 0)[0]; return float(r[0]), float(r[1])
    def pix(s, ra, de): return s.w.all_world2pix(np.c_[ra, de], 0, quiet=True)
    def at(s, ra, de, rad=.8):
        """Highest S/N within rad arcsec of a place; None if masked or off the chip."""
        x, y = s.pix([ra], [de])[0]; r = rad / .262; ny, nx = s.a.shape
        if not (10 < x < nx - 10 and 10 < y < ny - 10): return None
        j0, i0 = int(y) - 5, int(x) - 5; j0, i0 = max(j0, 0), max(i0, 0); c = s.sn[j0:j0 + 12, i0:i0 + 12]; yy, xx = np.indices(c.shape); k = np.hypot(xx + i0 - x, yy + j0 - y) <= r; v = c[k]
        return None if np.isnan(v).mean() > .4 else float(np.nanmax(v))
def inside(ra, de, RA, DE):
    """chi2 of places (ra, de) in the cloud (RA, DE) with a floor of 0.7 arcsec, and distance to the nearest member (arcsec)."""
    m0, d0 = np.median(np.unwrap(RA, period=360)), np.median(DE); c = np.cos(np.radians(d0)); P = np.c_[((RA - m0 + 180) % 360 - 180) * c, DE - d0] * 3600; q = np.c_[((np.atleast_1d(ra) - m0 + 180) % 360 - 180) * c, np.atleast_1d(de) - d0] * 3600; V = np.cov(P.T) + np.eye(2) * .5; m = P.mean(0)
    chi = np.einsum('ni,ij,nj->n', q - m, np.linalg.inv(V), q - m); from scipy.spatial import cKDTree; return chi, cKDTree(P).query(q)[0], np.sqrt(np.linalg.eigvalsh(V))
CHI = 16.
def sources(C, RA, DE, refs, ref2=(), snmin=5.):
    """Star-like sources in the region of the cloud, with S/N at the same place in the other-night chips."""
    ny, nx = C.a.shape; xy = C.pix(RA, DE); x0, x1 = np.nanpercentile(xy[:, 0], [.2, 99.8]); y0, y1 = np.nanpercentile(xy[:, 1], [.2, 99.8]); pad = 1.2 * max(x1 - x0, y1 - y0) / 2 + 15; x0, x1, y0, y1 = int(max(10, x0 - pad)), int(min(nx - 10, x1 + pad)), int(max(10, y0 - pad)), int(min(ny - 10, y1 + pad)); out = []
    if x1 - x0 < 5 or y1 - y0 < 5: return out
    S = np.nan_to_num(C.sn[y0:y1, x0:x1], nan=-9); pk = np.argwhere((S == maximum_filter(S, 5)) & (S >= snmin))
    if not len(pk): return out
    r = C.w.all_pix2world(pk[:, ::-1] + [x0, y0], 0); chi, near, _ = inside(r[:, 0], r[:, 1], RA, DE)
    for (j, i), (ra, de), q, nd in zip(pk, r, chi, near):
        if q > CHI and nd > 1.5: continue
        f = C.fit(i + x0, j + y0); o = dict(chip=C.name, mjd=round(C.mjd, 6), ra=float(ra), dec=float(de), sn=round(float(S[j, i]), 1), chi2=round(float(q), 1), x=int(i + x0), y=int(j + y0))
        if f and np.hypot(f['x'] - i - x0, f['y'] - j - y0) < 2.5: o['ra'], o['dec'] = C.sky(f['x'], f['y']); o.update(width=round(f['sig'] / C.sig, 2), ratio=round(f['ratio'], 2), mag=round(float(C.zp - 2.5 * np.log10(max(f['flux'], 1e-9) / C.exp)), 2) if C.zp else None)
        o['magpk'] = round(float(C.zp - 2.5 * np.log10(o['sn'] * C.sd / C.flux1 / C.exp)), 2) if C.zp else None
        o['other'] = [(D.name, round(v, 1)) for D in refs for v in [D.at(o['ra'], o['dec'])] if v is not None]; out.append(o)
    return out
def whole(C, refs, V, band):
    """Every passing source of the whole chip where at least one other-night chip is usable: for counts on moved clouds."""
    S = np.nan_to_num(C.sn, nan=-9); pk = np.argwhere((S == maximum_filter(S, 5)) & (S >= 5)); ny, nx = S.shape; pk = pk[(pk[:, 0] > 10) & (pk[:, 0] < ny - 10) & (pk[:, 1] > 10) & (pk[:, 1] < nx - 10)]; out = []
    r = C.w.all_pix2world(pk[:, ::-1], 0); g = np.mgrid[100:ny - 100:220, 100:nx - 100:220].reshape(2, -1).T; gs = C.w.all_pix2world(g[:, ::-1], 0); cov = float(np.mean([any(D.at(a, d) is not None for D in refs) for a, d in gs]))
    keep = np.ones(len(pk), bool); seen = np.zeros(len(pk), bool)
    for D in refs:                                              # one look-up in the map of the other night for all sources at once
        xy = np.nan_to_num(D.pix(r[:, 0], r[:, 1]), nan=-99); i, j = np.rint(xy).astype(int).T; my, mx = D.a.shape; ok = (i > 10) & (i < mx - 10) & (j > 10) & (j < my - 10); M = maximum_filter(np.nan_to_num(D.sn, nan=99), 5); v = np.full(len(pk), np.nan); v[ok] = M[j[ok], i[ok]]; seen |= ok & (v < 90); keep &= ~(ok & (v >= 3.5) & (v < 90))
    for (j, i), (ra, de) in zip(pk[keep & seen], r[keep & seen]):
        o = dict(sn=float(S[j, i]), ra=float(ra), dec=float(de)); f = C.fit(i, j)
        if not f or np.hypot(f['x'] - i, f['y'] - j) > 2.5: continue
        o['ra'], o['dec'] = C.sky(f['x'], f['y']); o.update(width=f['sig'] / C.sig, ratio=f['ratio'], magpk=float(C.zp - 2.5 * np.log10(o['sn'] * C.sd / C.flux1 / C.exp)))
        if good(o) and bright(o, V, band): out.append([round(o['ra'], 6), round(o['dec'], 6), round(o['sn'], 1), round(o['magpk'], 2)])
    return cov, out
def good(o, wide=False):
    """Star-like by the rule; below S/N 8 a wider range, set by planted copies (see decam_test)."""
    lo, hi, rr = (.7, 1.4, 1.35) if o['sn'] >= 8 else (.55, 1.7, 1.9)
    return o.get('width') is not None and lo <= o['width'] <= hi and o['ratio'] <= rr
def free(o): return sum(v < 3.5 for _, v in o['other']) >= 1 and all(v < 3.5 for _, v in o['other'])
def bright(o, V, band, d=1.0): return o['magpk'] is None or abs(o['magpk'] - (V + COL[band])) <= d + .3 / max(o['sn'] / 5, 1)
def plant(C, RA, DE, refs, mag, n=60, seed=0):
    """Share of cloud members at which a planted star of this magnitude passes the same search (S/N, shape, nothing on other nights)."""
    rng = np.random.default_rng(seed); k = rng.choice(len(RA), min(n, len(RA)), replace=False); xy = C.pix(RA[k], DE[k]); ny, nx = C.a.shape; ok = []; fl = C.exp * 10**(.4 * (C.zp - mag)); g = float(C.h.get('GAIN', 0) or C.h.get('GAINA', 0) or 4.); h = 20
    for (x, y), r, d in zip(xy, RA[k], DE[k]):
        i, j = int(round(x)), int(round(y))
        if not (h + 10 < i < nx - h - 10 and h + 10 < j < ny - h - 10): ok.append(False); continue
        sl = (slice(j - h, j + h + 1), slice(i - h, i + h + 1)); keep = C.a[sl].copy(); yy, xx = np.mgrid[-h:h + 1, -h:h + 1]; m = fl * np.exp(-((xx + i - x)**2 + (yy + j - y)**2) / 2 / C.sig**2) / (2 * np.pi * C.sig**2); C.a[sl] = keep + m + rng.normal(size=m.shape) * np.sqrt(np.maximum(m, 0) / g)
        A = C.a[sl]; B = ~C.bad[sl]; G = gaussian_filter(np.where(B, A, 0), C.sig) / np.maximum(gaussian_filter(B.astype(float), C.sig), .3); S = (G / C.sd)[h - 3:h + 4, h - 3:h + 4]; v = S.max(); jj, ii = np.unravel_index(S.argmax(), S.shape); f = C.fit(i + ii - 3, j + jj - 3); C.a[sl] = keep
        o = dict(sn=v, other=[(D.name, q) for D in refs for q in [D.at(r, d)] if q is not None]); good_ = False
        if f and not C.bad[j - 1:j + 2, i - 1:i + 2].any(): o.update(width=f['sig'] / C.sig, ratio=f['ratio'], magpk=mag); good_ = v >= 5 and good(o) and free(o) and np.hypot(f['x'] - x, f['y'] - y) * .262 < .8
        ok.append(bool(good_))
    return np.array(ok), k
def refs_for(ra, de, mjd, band, n=2):
    """Best chips of other nights at the place, at least 0.6 days from this image. Same band counts most: a red star is missing in a shallow g image.
    Other searched nights may serve: the slowest signal moves 20 arcsec a day. (Changed 00:42 UTC, after C7 showed faint stars as passing sources.)"""
    L = [q for q in listing(ra, de) if abs(q[2] - mjd) > .6 and q[1] in 'griz']; by = {}; w = lambda q: q[3] * dict(r=1.5, i=1.2, g=1.3, z=.5)[q[1]] * (3 if q[1] == band else 1)
    for q in L: by.setdefault(int(q[2] - .1), []).append(q)
    return sorted([max(v, key=w) for v in by.values()], key=lambda q: -w(q))[:n], len(L)
def zps():
    f = W + '/zp.json'
    return json.load(open(f)) if os.path.exists(f) else {}
pool = ThreadPoolExecutor(2)
def run(no, maxday=60, log=print, expo=None, cl=None, V=None, nref=2, planted=True):
    C0 = cl or cloud.Cloud(no, n=3000, span=80); J = expo if expo is not None else json.load(open(W + '/ccds.json'))[no]; V = V or C0.o['V'] or 22.3; out = dict(no=no, name=C0.o['name'], V=V, exposures=[]); mj = [q['mjd'] for q in J]
    for q in J:
        if abs(q['day']) > maxday: continue
        e = dict(image=q['image'].split('/')[-1], day=q['day'], filt=q['filt'], depth5=q['depth5'], sources=[], chips=[]); band = q['filt'] if q['filt'] in COL else 'r'; C0.reach(abs(q['day']) + 6); RA, DE = C0.places(q['mjd'] + q['exptime'] / 172800, 'decam'); e['cloud'] = inside(RA[:1], DE[:1], RA, DE)[2].round(1).tolist()[::-1]; rec = {}
        for cn, ex, _, sh in q['chips']:
            name = f"decam-{ex}-{cn}"
            try:
                zp = q.get('zp'); C = Chip(name, zp or 25.); C.zp = zp or zeropoint(C, q['filt']); xy = C.pix(RA, DE); ny, nx = C.a.shape; on = (xy[:, 0] > 5) & (xy[:, 0] < nx - 5) & (xy[:, 1] > 5) & (xy[:, 1] < ny - 5)
                if not on.any(): e['chips'].append([name, 'off']); continue
                a, d = np.median(RA[on]), np.median(DE[on]); P, nl = refs_for(a, d, q['mjd'], q['filt'], nref); refs = []; pre = [pool.submit(chipfile, k_, p[0]) for p in P for k_ in ('image', 'dq')]
                for p in P:
                    try: D_ = Chip(p[0]); D_.a = np.lib.stride_tricks.as_strided(np.zeros(1, 'f4'), D_.a.shape, (0, 0)); refs.append(D_)          # of the other nights only the map is kept
                    except Exception as x: log('   ref failed', p[0], str(x)[:60])
                s = sources(C, RA, DE, refs); wh = whole(C, refs, V, band); e.setdefault('field', []).append(dict(chip=name, mjd=C.mjd, refcover=round(wh[0], 2), corners=C.w.all_pix2world([[0, 0], [nx, 0], [nx, ny], [0, ny]], 0).tolist(), src=wh[1])); e['sources'] += [dict(o, band=band) for o in s]; t = [name, round(float(on.mean()), 2), f'fwhm {C.fwhm:.2f}', f'lim5 {C.zp - 2.5*np.log10(5*C.sd/C.flux1/C.exp):.2f}', f'zp {C.zp:.2f}', [r.name + ' ' + p[1] for r, p in zip(refs, P)], nl]
                if planted:
                    for dm in (0., .7):
                        ok, k = plant(C, RA[on], DE[on], refs, V + COL[band] + dm); idx = np.where(on)[0][k]; rec.setdefault(str(dm), []).append((float(on.mean()), float(ok.mean())))
                    t.append('whole chip %d passing, refs cover %.2f' % (len(wh[1]), wh[0])); t.append('planted %.2f %.2f' % (rec['0.0'][-1][1], rec['0.7'][-1][1]))
                e['chips'].append(t)
            except Exception as x: e['chips'].append([name, 'failed ' + repr(x)[:100]])
        e['recovered'] = {k: round(sum(a * b for a, b in v), 3) for k, v in rec.items()}; e['nsrc'] = len(e['sources']); e['pass'] = [o for o in e['sources'] if good(o) and free(o) and bright(o, V, band)]; out['exposures'].append(e)
        log(no, e['image'][:24], '%+.1f' % e['day'], e['filt'], 'cloud', e['cloud'], 'rec', e['recovered'], 'sources', e['nsrc'], 'pass', [(round(o['ra'], 5), round(o['dec'], 5), o['sn'], o['magpk'], o.get('width'), 'chi2', o['chi2'], o['other']) for o in e['pass']][:8], [c[1:5] + c[7:] for c in e['chips']], flush=True)
    json.dump(out, open(f'{W}/dec/{no}.json', 'w'), indent=0); return out
_g = {}
def zeropoint(C, band):
    """AB zero point (counts per second) from Legacy Surveys DR10 or NSC DR2 stars on the chip; falls back to the usual DECam values."""
    f = W + '/zpt.json'                                   # from the Legacy Surveys table; 0.13 is the light a Gaussian misses (measured on ten chips against NSC DR2)
    if not hasattr(zeropoint, 'T'): zeropoint.T = json.load(open(f)) if os.path.exists(f) else {}
    if zeropoint.T.get(C.name, 0) > 20: return zeropoint.T[C.name] - .13
    dflt = dict(g=25.1, r=25.3, i=25.2, z=24.9, Y=23.9).get(band, 25.); ny, nx = C.a.shape; ra, de = C.sky(nx / 2, ny / 2)
    try:
        b = band if band in 'griz' else 'z'; q = f"SELECT ra,dec,{b}mag FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra:.5f},{de:.5f},0.12) AND {b}mag BETWEEN 17.5 AND 20.5 AND class_star>0.8 AND ndet>1 LIMIT 400"
        t = get('https://datalab.noirlab.edu/tap/sync', tries=3, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q)).decode().strip().split('\n')[1:]; R = np.array([[float(v) for v in l.split(',')] for l in t if l]); xy = C.pix(R[:, 0], R[:, 1]); z = []
        for (x, y), m in zip(xy, R[:, 2]):
            v = C.at(*C.sky(x, y), .6)
            if v and v > 20: z.append(m + 2.5 * np.log10(v * C.sd / C.flux1 / C.exp))
        if len(z) >= 8: C.nzp = len(z); return float(np.median(z))
    except Exception: pass
    C.nzp = 0; return dflt
if __name__ == '__main__':
    a = sys.argv; run(a[1], float(a[2]) if len(a) > 2 else 60)
