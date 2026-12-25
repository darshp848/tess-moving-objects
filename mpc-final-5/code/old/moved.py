"""How often does a moved region of an SDSS frame hold a source that BOTH programs of p4-1 accept?
Whole-frame version: peaks of S/N 5 are found once, both programs' written limits are applied to each, regions are then counted by geometry.
moved.py PRED.json MEASURED3.json OUT.json RUN   env S (work folder with old/, img/), OPEN_WORK, PYTHONPATH = p4/code and p4/second/helpers3"""
import os, sys, json, io, numpy as np, warnings; warnings.filterwarnings('ignore')
import requests, sep, imgs, tie, biggaia, three_test, job2, job3, measure3 as M
from scipy.ndimage import gaussian_filter, maximum_filter
from astropy.io import fits
S = M.S = os.environ['S']; PRED = json.load(open(sys.argv[1])); OLD = json.load(open(sys.argv[2]))
CH = {'602494': [('669902', 'r', 'S3 S9'), ('768266', 'r', 'S3 S10 S16'), ('768670', 'g', 'S3 S10 S16'), ('768265', 'g', 'S2 S8'), ('679792', 'g', 'S3 S9'), ('769952', 'r', 'S7 S13')], '1659': [('680065', 'r', 'S21 S22 S26 S29 S30'), ('768660', 'g', 'S21 S22 S26 S29 S30'), ('1317479', 'r', 'S8 S14 S20'), ('771848', 'r', 'S20 S21 S25'), ('768663', 'r', 'S27 S30 S31'), ('678263', 'r', 'N28'), ('769953', 'g', 'S27 S30 S31')], '2576': [('669902', 'r', 'S2 S3 S9'), ('679792', 'g', 'S2 S3 S9'), ('768266', 'r', 'S3 S10 S16'), ('768670', 'g', 'S3 S10 S16'), ('769952', 'r', 'S6 S7 S13'), ('768265', 'g', 'S1 S2 S8')]}
EXPMAG = {'sdss-1659-2-158-r': 22.108, 'sdss-1659-2-158-g': 22.708, 'sdss-2576-5-52-r': 22.136, 'cfht-602494': 21.925}
NIGHT = {'sdss-1659-2-158-r': '2000-09-03', 'sdss-1659-2-158-g': '2000-09-03', 'sdss-2576-5-52-r': '2001-09-19', 'cfht-602494': '2001-09-11'}
sepas = lambda a, d, b, e: np.hypot((a - b) * np.cos(np.radians(d)), d - e) * 3600
def first3(L):
    """at most three nights for one place, in the order of CH (as in p4-1, where 2 to 4 nights were read)"""
    n = []; [n.append(e) for e, *_ in L if e not in n]; return [z for z in L if z[0] in n[:3]]
class Ref2:
    """Other-night chip as program 2 reads it: matched filter with its own star width, noise from the neighbourhood."""
    def __init__(s, D):
        s.D = D; f = f'{S}/img/{D.name}'; d = fits.open(f + '.image.fits')[1].data.astype(np.float32).copy(order='C'); s.bad = fits.open(f + '.dq.fits')[1].data != 0
        s.bk = sep.Background(d, mask=s.bad, bw=96, bh=96); im = d - s.bk.back(); s.sig = D.sig; s.mf = gaussian_filter(np.where(s.bad, 0, im), s.sig) * 4 * np.pi * s.sig**2; s.zp = None
        z = []; g = D.G_
        for (x, y), m in zip(D.pix(g[:, 0], g[:, 1]), g[:, 2]):
            if 17 < m < 20.5 and 20 < x < d.shape[1] - 20 and 20 < y < d.shape[0] - 20: v = s.mf[int(round(y)) - 1:int(round(y)) + 2, int(round(x)) - 1:int(round(x)) + 2].max(); v > 0 and z.append(m + 2.5 * np.log10(v))
        s.zp = float(np.median(z))
    def look(s, ra, de):
        x, y = s.D.pix([ra], [de])[0]; ny, nx = s.mf.shape
        if not (30 < x < nx - 30 and 30 < y < ny - 30): return None
        i, j = int(round(x)), int(round(y)); a, b = max(0, j - 165), max(0, i - 165); c = s.mf[a:j + 166, b:i + 166]; q = ~s.bad[a:j + 166, b:i + 166]
        if q.mean() < .3: return None
        md = np.median(c[q]); no = 1.4826 * np.median(abs(c[q] - md)); yy, xx = np.mgrid[a:a + c.shape[0], b:b + c.shape[1]]; k = np.hypot(xx - x, yy - y) * .262 <= 1.
        return float(((c - md) / no)[k].max()), int((~q)[k].sum()), float(s.zp - 2.5 * np.log10(5 * no))
def lscat(ra0, ra1, de0, de1):
    f = f'{S}/dl/ls_{ra0:.3f}_{de0:.3f}.fits'
    if not os.path.exists(f):
        r = requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits', params=dict(ralo=ra0, rahi=ra1, declo=de0, dechi=de1), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=180); r.raise_for_status(); assert r.content[:6] == b'SIMPLE'; open(f, 'wb').write(r.content)
    T = fits.open(f)[1].data; m = np.stack([np.where(T['flux_' + b] > 0, 22.5 - 2.5 * np.log10(np.maximum(T['flux_' + b], 1e-9)), 99) for b in 'grz']).min(0); return np.array(T['ra'], float), np.array(T['dec'], float), m
def frame(n):
    run = n.split('-')[1]; C, b = job3.load(n); ny, nx = C.a.shape; print(n, 'fwhm %.2f' % C.fwhm, 'gaia', C.nt, flush=True); R = {}
    for e, bb, cs in CH[run]:
        for c in cs.split():
            k = f'decam-{e}-{c}'
            try: D = imgs.Chip(k); D.zp = 25.2; tie.prepare(D, None, 60); R[k] = (e, D)
            except Exception as x: print('  ref', k, repr(x)[:80], flush=True)
    refs = [D for _, D in R.values()]
    # ---- program 1
    m0 = EXPMAG[n]; P = three_test.plant(C, m0); lo = P[(P[:, 0] >= 4.5) & (P[:, 0] < 8)]; wide = (min(.7, float(np.percentile(lo[:, 1], 2.5))), max(1.4, float(np.percentile(lo[:, 1], 97.5))), max(1.6, float(np.percentile(lo[:, 2], 97.5)))) if len(lo) > 20 else (.7, 1.4, 1.6)
    Z = np.nan_to_num(C.sn, nan=-9); p1 = []; npk = 0
    for y, x in np.argwhere((Z == maximum_filter(Z, 5)) & (Z >= 5)):
        if not (10 <= x < nx - 10 and 10 <= y < ny - 10): continue
        m = tie.measure(C, x, y, b); npk += 1
        if not m or np.hypot(m['x'] - x, m['y'] - y) > 2.5: continue
        rf = [(D, v) for _, D, v in first3([(e, D, v) for e, D in R.values() for v in [D.at(m['ra'], m['dec'], 1.)] if v is not None])]
        if not rf: continue
        ok = wide[0] <= m['width'] <= wide[1] and m['ratio'] <= wide[2] and abs(m['mag'] - m0) <= 1 and all(v < 3.5 for _, v in rf); fin = ok and m['sn'] >= 5 and len(rf) >= 2 and not any((job2.nearpeak(D, m['ra'], m['dec']) or 0) >= 5 for D, _ in rf) and not job2.near_bad(C, m['x'], m['y']) and C.nt >= 15 and 10 <= m['x'] < nx - 10 and 10 <= m['y'] < ny - 10
        if all(v < 3.5 for _, v in rf): p1.append(dict(ra=m['ra'], dec=m['dec'], x=m['x'], y=m['y'], sn=m['sn'], mag=m['mag'], width=m['width'], ratio=m['ratio'], ok=bool(ok), accepted=bool(fin)))
    print('  program 1: peaks', npk, 'not seen on other nights', len(p1), 'accepted', sum(q['accepted'] for q in p1), 'limits', np.round(wide, 2), flush=True)
    # ---- program 2
    ra0, de0 = C.sky(nx / 2, ny / 2); d, bad = M.load(dict(kind='sdss frame' if n[0] == 's' else 'cfht 12k', name=n, ra=ra0, dec=de0))[:2]; d = np.ascontiguousarray(d, dtype=np.float32); bk = sep.Background(d, mask=bad, bw=96, bh=96); im = d - bk.back(); imn = im.copy(); imn[bad] = np.nan; imn = imn.astype(float)
    gxy = C.pix(C.G_[:, 0], C.G_[:, 1]); st = [i for i in range(len(gxy)) if 16 < C.G_[i, 2] < 19.5 and 30 < gxy[i, 0] < nx - 30 and 30 < gxy[i, 1] < ny - 30]; w = [M.gfit(imn, *gxy[i], 1.4, free=True) for i in st]; sig = float(np.median([q['sig'] for q in w if q])); fz = [(M.gfit(imn, *gxy[i], sig), C.G_[i, 2]) for i in st]; zp = float(np.median([m + 2.5 * np.log10(q['flux']) for q, m in fz if q and q['flux'] > 0]))
    mf = gaussian_filter(np.where(bad, 0, im).astype(float), sig) * 4 * np.pi * sig**2; SN = np.zeros_like(mf); h = max(101, int(41 / C.px)); bad = bad | C.bad
    for a in range(0, ny, 50):
        for c in range(0, nx, 50): u = mf[max(0, a + 25 - h):a + 25 + h, max(0, c + 25 - h):c + 25 + h][~bad[max(0, a + 25 - h):a + 25 + h, max(0, c + 25 - h):c + 25 + h]]; u = u if len(u) else np.arange(9.); md = np.median(u); SN[a:a + 50, c:c + 50] = (mf[a:a + 50, c:c + 50] - md) / (1.4826 * np.median(abs(u - md)))
    p2 = []; r2 = [(e, Ref2(D)) for e, D in R.values()]; cn = [C.sky(x, y) for x in (0, nx) for y in (0, ny)]; ca = np.array(cn); la, ld, lm = lscat(ca[:, 0].min(), ca[:, 0].max(), ca[:, 1].min(), ca[:, 1].max()); npk = 0; print('  legacy sources', len(la), 'sig', round(sig, 2), 'zp', round(zp, 2), flush=True)
    def copies(s):
        """as finish3.py: 300 copies of the same height at blank places near the source"""
        rng = np.random.default_rng(777); hh = 450; y0, x0 = int(s['y']), int(s['x']); ya, xa = max(0, y0 - hh), max(0, x0 - hh); c = imn[ya:y0 + hh, xa:x0 + hh]; cb = ~np.isfinite(c); f_ = gaussian_filter(np.where(cb, 0, c), sig); md = np.median(f_[~cb]); no = 1.4826 * np.median(abs(f_[~cb] - md)); S_ = (f_ - md) / no; h2 = int(np.ceil(3 * sig)) + 2; W, Q = [], []
        for t in range(20000):
            if len(W) >= 300: break
            qx, qy = rng.uniform(h2 + 8, c.shape[1] - h2 - 9), rng.uniform(h2 + 8, c.shape[0] - h2 - 9); ix, iy = int(round(qx)), int(round(qy)); g = (slice(iy - h2, iy + h2 + 1), slice(ix - h2, ix + h2 + 1))
            if abs(S_[g]).max() > 3 or cb[g].any(): continue
            Y, X = np.mgrid[g]; sub = c[iy - h2 - 6:iy + h2 + 7, ix - h2 - 6:ix + h2 + 7].copy()
            if sub.shape != (2 * h2 + 13,) * 2: continue
            sub[6:-6, 6:-6] += rng.poisson(np.clip(s['amp'] * np.exp(-((X - qx)**2 + (Y - qy)**2) / (2 * sig**2)), 0, None)); sm = gaussian_filter(np.nan_to_num(sub), sig); c0 = sm.shape[0] // 2; w_ = sm[c0 - 2:c0 + 3, c0 - 2:c0 + 3]; i, j = np.unravel_index(np.argmax(w_), w_.shape); r1 = M.gfit(sub, c0 - 2 + j, c0 - 2 + i, sig); f = M.gfit(sub, r1['x'], r1['y'], sig, free=True) if r1 else None
            if f: W.append(f['sig'] / sig); Q.append(f['ratio'])
        return np.percentile(W, [2.5, 97.5]), np.percentile(Q, [2.5, 97.5])
    for y, x in np.argwhere((SN == maximum_filter(SN, 5)) & (SN >= 5) & ~bad):
        if not (12 <= x < nx - 12 and 12 <= y < ny - 12): continue
        npk += 1; r = M.gfit(imn, x, y, sig)
        if r is None: continue
        ra, de = C.sky(r['x'], r['y']); mag = float(zp - 2.5 * np.log10(r['flux'])) if r['flux'] > 0 else 99
        if sepas(ra, de, C.G_[:, 0], C.G_[:, 1]).min() < 1: continue
        k = sepas(ra, de, la, ld) <= 2
        if k.any() and lm[k].min() < mag + 2.5: continue
        v = [(e, D.look(ra, de)) for e, D in r2]; v = first3([(e, q) for e, q in v if q])
        if any(q[0] >= 3.5 for _, q in v) or len({e for e, q in v if q[1] == 0 and q[2] >= mag}) < 2: continue
        f = M.gfit(imn, r['x'], r['y'], sig, free=True); s = dict(ra=ra, dec=de, x=float(r['x']), y=float(r['y']), amp=float(r['amp']), sn=float(SN[y, x]), mag=mag, width=float(f['sig'] / sig), ratio=float(f['ratio'])); ok = .7 <= s['width'] <= 1.4 and s['ratio'] < 1.6
        if not ok and s['sn'] < 8: a_, b_ = copies(s); ok = a_[0] <= s['width'] <= a_[1] and b_[0] <= s['ratio'] <= b_[1]
        s['accepted'] = bool(ok); p2.append(s)
    print('  program 2: peaks', npk, 'not seen on other nights', len(p2), 'accepted', sum(q['accepted'] for q in p2), flush=True)
    # check of the whole-frame version against the blind result of p4-1
    chk = []
    for r in OLD:
        if r['name'] != n: continue
        for s in r.get('sources', []):
            if s['sn'] >= 5: q = [z for z in p2 if sepas(z['ra'], z['dec'], s['ra'], s['dec']) < .5]; chk.append((bool(s['accepted']), bool(q and q[0]['accepted']), round(s['sn'], 2), round(q[0]['sn'], 2) if q else None, s['reason'][:40]))
    print('  check: same verdict in', sum(a == b for a, b, *_ in chk), 'of', len(chk), [c for c in chk if c[0] != c[1] or c[0]], flush=True)
    both = [dict(a, sn2=b['sn']) for a in p1 if a['accepted'] for b in p2 if b['accepted'] and sepas(a['ra'], a['dec'], b['ra'], b['dec']) < .5]; pl = next(q for q in PRED[NIGHT[n]]['places'] if q['id'] == n)
    cov = np.array([[any(D.at(*C.sky(x, y), 1.) is not None for D in refs) for x in range(20, nx - 15, 40)] for y in range(20, ny - 15, 40)])
    return dict(frame=n, both=both, first=[q for q in p1 if q['accepted']], second=[q for q in p2 if q['accepted']], place=pl, xy=[float(v) for v in C.pix([pl['ra']], [pl['dec']])[0]], nx=nx, ny=ny, px=C.px, coverage=float(cov.mean()), check=chk, limits_first=wide, sky0=[ra0, de0]), C
def regions(f, C, T, N=200000, seed=3, acc='both', excl=6.):
    """share of N random places whose 3-sigma ellipse (matrix T, arcsec^2 already times 9) holds an accepted source"""
    rng = np.random.default_rng(seed); x, y = rng.uniform(15, f['nx'] - 15, N), rng.uniform(15, f['ny'] - 15, N); keep = np.hypot(x - f['xy'][0], y - f['xy'][1]) * f['px'] > excl; hit = np.zeros(N, bool); A = np.array(C.sky(f['nx'] / 2, f['ny'] / 2)); B = [np.array(C.sky(f['nx'] / 2 + a, f['ny'] / 2 + b)) - A for a, b in ((1, 0), (0, 1))]; J = np.array(B).T * 3600 * np.array([[np.cos(np.radians(A[1]))], [1]]); Ti = np.linalg.inv(T)
    for s in f[acc]:
        if np.hypot(s['x'] - f['xy'][0], s['y'] - f['xy'][1]) * f['px'] < excl: continue
        d = J @ np.stack([s['x'] - x, s['y'] - y]); hit |= np.einsum('in,ij,jn->n', d, Ti, d) <= 1
    return hit & keep, keep
if __name__ == '__main__':
    out = {}; CC = {}
    for n in [k for k in EXPMAG if sys.argv[4] in k]:
        f, C = frame(n); out[n] = f; CC[n] = C; T = 9 * np.array(f['place']['cov_total'])
        for a in ('both', 'first', 'second'): h, k = regions(f, C, T, acc=a); h2, _ = regions(f, C, np.eye(2) * 2.25, acc=a); h1, k1 = regions(f, C, T, N=1000, acc=a, seed=8); f['moved_' + a] = dict(n=int(k.sum()), hits=int(h.sum()), share=float(h.sum() / k.sum()), first_1000=[int(h1.sum()), int(k1.sum())], share_circle_1p5=float(h2.sum() / k.sum()), hits_circle_1p5=int(h2.sum()))
        T16 = 9 * np.array(next(q for q in PRED['all_old_left_out']['places'] if q['id'] == n)['cov_total']); h, k = regions(f, C, T16, excl=20); f['moved_both_orbit_2016_2024'] = dict(area=float(np.pi * np.sqrt(np.linalg.det(T16))), hits=int(h.sum()), n=int(k.sum()), share=float(h.sum() / k.sum()))
        print('  accepted by both at', [(round(q['x']), round(q['y']), q['sn'], round(q['sn2'], 1)) for q in f['both']], 'place', np.round(f['xy']), {k: v for k, v in f.items() if k.startswith('moved')}, flush=True); json.dump(out, open(sys.argv[3], 'w'), indent=1, default=float)
    if sys.argv[4] != '1659': sys.exit()
    # pair r and g of the same night: the same shift for both regions, both must hold one
    r, g = out['sdss-1659-2-158-r'], out['sdss-1659-2-158-g']; Cr, Cg = CC['sdss-1659-2-158-r'], CC['sdss-1659-2-158-g']; res = {}
    for nm, Tr, Tg in (('region', 9 * np.array(r['place']['cov_total']), 9 * np.array(g['place']['cov_total'])), ('circle_1p5', np.eye(2) * 2.25, np.eye(2) * 2.25)):
        pr = [(a, b, sepas(a['ra'], a['dec'], b['ra'], b['dec'])) for a in r['both'] for b in g['both'] if sepas(a['ra'], a['dec'], b['ra'], b['dec']) < 4]; res[nm] = [(round(a['x']), round(a['y']), a['sn'], b['sn'], round(float(s), 2)) for a, b, s in pr]
        hr, k1 = regions(r, Cr, Tr); x_hits = 0
        for a, b, s in pr:
            if np.hypot(a['x'] - r['xy'][0], a['y'] - r['xy'][1]) * f['px'] > 6: x_hits += 1
        res[nm + '_pairs_elsewhere'] = x_hits
    out['pair_r_g_2000'] = res; print(res); json.dump(out, open(sys.argv[3], 'w'), indent=1, default=float)
