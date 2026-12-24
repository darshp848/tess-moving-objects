#!/usr/bin/env python3
"""Session F: DECam single exposures (Legacy Surveys viewer, ls-dr10) at the places predicted by an fz.py chain.
  dz.py list  START.json CHAIN.pkl OUT.json [mjd0 mjd1]   exposure list and predicted places with errors (no pixels)
  dz.py look  START.json CHAIN.pkl LIST.json OUT.json CACHE   pixels, rule of the rules file
Rule (lead's recipe): a source of S/N >= 5 inside the 95% region (floor 1.5 arcsec radius), below 3.5 at the same sky place in every image of another night
(at least 3 such images), and the same test at 50 shifted places."""
import sys, json, math, os, pickle, re, gzip, time, numpy as np, requests, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../../../tools/b'))
import archives as A, arc, fz
from astropy.time import Time
A.SITES['decam'] = (-30.1691, -70.8065, 2207.)
AS = arc.AS; UA = {'User-Agent': 'research-client'}; LAY = 'ls-dr10'
def setup(start, chain):
    o = json.load(open(start)); P = fz.Path(o); d = pickle.load(open(chain, 'rb')); ch, zc = d['chain'], d['z']; P.set_ref(ch[int(zc.argmax())], 56400, 61440); rng = np.random.default_rng(3); return P, ch[rng.choice(len(ch), min(1500, len(ch)), replace=False)], ch[[int(zc.argmax())]]
def pred(P, q, mjd, site='decam'):
    t = np.atleast_1d(np.asarray(mjd, float)); ob = A.earth(t)[0].reshape(-1, 3) + (A.topo(site, tuple(t)) if site else 0); U = P.sky(q, t, ob); ra = np.degrees(np.arctan2(U[..., 1], U[..., 0])) % 360; de = np.degrees(np.arcsin(U[..., 2])); return ra, de      # (n, T)
def get(url, params=None, tries=4, timeout=90):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200: return r
            if r.status_code == 500: return None
        except Exception: pass
        time.sleep(2 * k + 1)
    return None
def at(ra, de):
    r = get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=LAY))
    return None if r is None else sorted(set(re.findall(r'/viewer/ccd/%s/([\w-]+)\.xhtml.*?(c4d_\d{6}_\d{6})' % re.escape(LAY), r.text)))
def tname(ref): return Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
def do_list(start, chain, out, m0=56300., m1=59800., step=2.):
    P, q, best = setup(start, chain); days = np.arange(m0, m1, step); ra, de = pred(P, best, days); ra, de = ra[0], de[0]; found = {}; noans = 0
    with cf.ThreadPoolExecutor(6) as ex: L = list(ex.map(lambda i: at(ra[i], de[i]), range(len(days))))
    for d, l in zip(days, L):
        if l is None: noans += 1; continue
        for ccd, ref in l:
            if abs(tname(ref) - d) <= step / 2 + .2: found[ref] = ccd
    rows = []
    for ref, ccd in sorted(found.items(), key=lambda x: x[0]):
        t = tname(ref) + 45 / 86400; r_, d_ = pred(P, q, [t]); r_, d_ = r_[:, 0], d_[:, 0]; r0, d0 = float(np.median(r_)), float(np.median(d_)); c = math.cos(math.radians(d0)); E, N = (r_ - r0) * c * 3600, (d_ - d0) * 3600; C = np.cov(np.c_[E, N].T)
        l = at(r0, d0); me = [x for x in (l or []) if x[1] == ref]
        rows.append(dict(image=ref, ccd=me[0][0] if me else None, mjd=t, ra=r0, dec=d0, cov=C.tolist(), sigma=[float(np.sqrt(C[0, 0])), float(np.sqrt(C[1, 1]))], on_ccd=bool(me), others=[x for x in (l or []) if x[1][4:10] != ref[4:10]]))
        print(ref, 'pred %.5f %.5f sigma %.1f %.1f arcsec' % (r0, d0, *rows[-1]['sigma']), 'on CCD' if me else 'NOT on a CCD', 'other-night images', len(rows[-1]['others']), flush=True)
    json.dump(dict(rows=rows, no_answer=noans, queried=len(days), span=[m0, m1]), open(out, 'w'), indent=1); print(len(rows), 'exposures;', noans, 'of', len(days), 'queries without answer')
def ccdimg(name, cache):
    from astropy.io import fits; from astropy.wcs import WCS
    f = os.path.join(cache, name + '.fits')
    if not os.path.exists(f):
        r = get(f'https://www.legacysurvey.org/viewer/image-data/{LAY}/{name}', timeout=120)
        if r is None: raise IOError('no image ' + name)
        b = r.content; open(f, 'wb').write(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    h = fits.open(f)[-1]; return h.data, WCS(h.header), h.header
def snmap(a, w, ra, de, half):
    from scipy.ndimage import gaussian_filter
    x, y = [int(round(float(v))) for v in w.all_world2pix(ra, de, 0)]; y0, x0 = max(0, y - half), max(0, x - half); s = np.array(a[y0:max(0, y + half + 1), x0:max(0, x + half + 1)], float)
    if min(s.shape) < 60: return None
    bad = ~np.isfinite(s) | (s == 0)
    if (~bad).sum() < 999: return None
    s = np.where(bad, 0, s - np.median(s[~bad])); G = gaussian_filter(s, 1.7); sd = 1.48 * np.median(np.abs(G[~bad] - np.median(G[~bad]))); yy, xx = np.indices(s.shape); r, d = w.all_pix2world(xx + x0, yy + y0, 0); return G / sd, r, d, s
def do_look(start, chain, lst, out, cache):
    from scipy.ndimage import maximum_filter
    os.makedirs(cache, exist_ok=True); rows = json.load(open(lst))['rows']; res = []
    for r in rows:
        if not r['on_ccd']: res.append(dict(image=r['image'], note='not on a CCD')); continue
        try:
            C = np.array(r['cov']) + np.eye(2) * .3 ** 2; iv = np.linalg.inv(C); rad95 = max(1.5, 2.45 * math.sqrt(np.linalg.eigvalsh(C).max())); half = int(max(150, rad95 / .262 + 80)); a, w, hd = ccdimg(r['ccd'], cache); m = snmap(a, w, r['ra'], r['dec'], half)
            if m is None: res.append(dict(image=r['image'], note='edge or masked')); print(r['image'], 'edge or masked'); continue
            sn, R, D, raw = m; c = math.cos(math.radians(r['dec'])); X, Y = (R - r['ra']) * c * 3600, (D - r['dec']) * 3600; ot = []
            for n_, ref in r['others'][:14]:
                try: q = snmap(*ccdimg(n_, cache)[:2], r['ra'], r['dec'], half + 10)
                except Exception: continue
                if q is not None: ot.append(q)
            chi = iv[0, 0] * X * X + 2 * iv[0, 1] * X * Y + iv[1, 1] * Y * Y; inside = (chi < 5.99) | (np.hypot(X, Y) < 1.5); pk = []
            for i, j in zip(*np.where((sn == maximum_filter(sn, 7)) & (sn >= 5))):
                v = [q[0][g].max() for q in ot if (g := np.hypot((q[1] - R[i, j]) * c, q[2] - D[i, j]) * 3600 < .6).any()]
                if len(v) >= 3 and max(v) < 3.5: pk.append((i, j, float(sn[i, j]), float(max(v)), len(v)))
            rng = np.random.default_rng(1); cnt = 0
            for _ in range(50):
                dy, dx = rng.integers(-half // 2, half // 2, 2)
                while abs(dy) < 12 and abs(dx) < 12: dy, dx = rng.integers(-half // 2, half // 2, 2)
                cnt += any(0 <= i - dy < sn.shape[0] and 0 <= j - dx < sn.shape[1] and inside[i - dy, j - dx] for i, j, *_ in pk)
            hits = []
            for i, j, s_, o_, n_ in pk:
                if not inside[i, j]: continue
                y0, y1, x0, x1 = max(i - 4, 0), i + 5, max(j - 4, 0), j + 5; st = np.clip(raw[y0:y1, x0:x1], 0, None); f = st.sum(); cy, cx = (np.indices(st.shape) * st).sum((1, 2)) / f; wr = float(np.interp(cx, np.arange(st.shape[1]), R[i, x0:x1])); wd = float(np.interp(cy, np.arange(st.shape[0]), D[y0:y1, j]))
                hits.append(dict(ra=wr, dec=wd, E=round((wr - r['ra']) * c * 3600, 2), N=round((wd - r['dec']) * 3600, 2), sn=round(s_, 1), other_nights_max=round(o_, 1), other_images=n_))
            at_pred = float(sn[np.unravel_index(np.argmin(X ** 2 + Y ** 2), X.shape)]); cen = float(sn[np.hypot(X, Y) < 1.5].max())
            res.append(dict(image=r['image'], mjd=r['mjd'], filt=str(hd.get('FILTER', '?'))[:1], exptime=hd.get('EXPTIME'), pred=[r['ra'], r['dec']], sigma=r['sigma'], rad95=rad95, other_images=len(ot), transients_in_cutout=len(pk), hits=hits, shifted_places_passing=f'{cnt}/50', sn_max_within_1p5=cen, noise_sd=None))
            print(r['image'], res[-1]['filt'], res[-1]['exptime'], 'sigma', [round(v, 1) for v in r['sigma']], 'others', len(ot), 'transients', len(pk), 'HITS', hits, 'shifted', f'{cnt}/50', 'best S/N within 1.5 arcsec', round(cen, 1), flush=True)
        except Exception as e: res.append(dict(image=r['image'], note=f'{type(e).__name__}: {str(e)[:100]}')); print(r['image'], res[-1]['note'], flush=True)
        json.dump(res, open(out, 'w'), indent=1)
if __name__ == '__main__':
    if sys.argv[1] == 'list': do_list(sys.argv[2], sys.argv[3], sys.argv[4], *[float(v) for v in sys.argv[5:7]])
    else: do_look(*sys.argv[2:7])
