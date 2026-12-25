"""A13 in Pan-STARRS: forced light in all single warps along the orbit, added with weights (rule of 25 December, 00:49 UTC in RULES.md). usage: ps1sum.py get | sum"""
import json, sys, os, urllib.parse, urllib.request, time, numpy as np, pred; from concurrent.futures import ThreadPoolExecutor; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; import warnings; warnings.filterwarnings('ignore')
D = '/tmp/w/ps1c/'; L = {}
for q in json.load(open('/tmp/w/a13/ps1.json')):
    if q['filter'] != 'y': L.setdefault((q['filter'], q['mjd'], q['projcell'], q['subcell']), q)
L = list(L.values()); N = 360
def get(u, f):
    if os.path.exists(f): return True
    for k in range(4):
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-client'}), timeout=60).read(); assert b[:6] == b'SIMPLE'; open(f, 'wb').write(b); return True
        except Exception as e: err = e; time.sleep(4 * 2**k)
    print('failed', f, repr(err)[:100]); return False
def cut(q, stack=False):
    fn = q['filename'] if not stack else f"/rings.v3.skycell/{q['projcell']}/{int(q['subcell']):03d}/rings.v3.skycell.{q['projcell']}.{int(q['subcell']):03d}.stk.i.unconv.fits"; return get('https://ps1images.stsci.edu' + fn, D + fn.split('/')[-1])
if __name__ == '__main__' and sys.argv[1] == 'get':
    with ThreadPoolExecutor(4) as ex: r = list(ex.map(lambda a: cut(*a), [(q, False) for q in L] + [(q, True) for q in {(q['projcell'], q['subcell']): q for q in L}.values()]))
    print(len(r), sum(r)); sys.exit()
import sep; from scipy.signal import fftconvolve; from scipy.ndimage import map_coordinates, binary_dilation; from scipy.optimize import least_squares
MAG = dict(g=23.0, r=22.46, i=22.2, z=22.02); R0 = 600
def load(q):
    """flux map (matched star shape, local sky removed) in a box of 300 arcsec around the place, noise, zero point, mask of stack sources; None if off"""
    try:
        x = next(h for h in fits.open(D + q['shortname']) if h.header.get('NAXIS') == 2 and h.data is not None); H = x.header; w = WCS(H); a, b = [int(round(float(v))) for v in w.all_world2pix(q['ra_obj'], q['dec_obj'], 0)]; ny, nx = x.shape; x0, y0 = max(0, a - R0), max(0, b - R0); s = np.s_[y0:min(ny, b + R0), x0:min(nx, a + R0)]; d = x.data[s].astype(float)
        if min(d.shape) < 300: return dict(q, why='off the cell')
        if H.get('BSOFTEN') is not None: d = H['BOFFSET'] + H['BSOFTEN'] * 2 * np.sinh(d * np.log(10) / 2.5)
        bad = ~np.isfinite(d); dd = np.where(bad, 0, d).astype('f4').copy(order='C'); bk = sep.Background(dd, mask=bad, bw=64, bh=64); dd = dd - bk.back(); dd[bad] = 0; ob = sep.extract(dd, 5, err=bk.globalrms, mask=bad); st = ob[(ob['flag'] == 0) & (ob['peak'] > 30 * bk.globalrms) & (ob['a'] / ob['b'] < 1.25)]; r2 = np.sqrt(st['a'] * st['b']); st = st[r2 > 1.3]; r2 = r2[r2 > 1.3]
        if len(st) < 5: return dict(q, why='few stars')
        m0 = np.percentile(r2, 35); st = st[(r2 < 1.25 * m0) & (r2 > .8 * m0)]; yy, xx = np.mgrid[-10:11, -10:11]; fw = []; g = lambda p, X, Y: p[0] * (1 + ((X - p[1])**2 + (Y - p[2])**2) / p[3]**2)**(-p[4])
        for o in st[:40]:
            i, j = int(round(o['x'])), int(round(o['y'])); t = dd[j-10:j+11, i-10:i+11]
            if t.shape == (21, 21) and not bad[j-10:j+11, i-10:i+11].any(): z = least_squares(lambda p: (g(p, xx, yy) - t / o['flux']).ravel(), [t.max() / o['flux'], 0, 0, 3, 3], bounds=([0, -3, -3, .5, 1.5], [np.inf, 3, 3, 15, 8])).x; fw.append((z[3], z[4]))
        A, B = np.median(fw, 0); F = 2 * A * np.sqrt(2**(1 / B) - 1); R = max(5, int(1.3 * F)); Y, X = np.mgrid[-R:R+1, -R:R+1]; m = (B - 1) / np.pi / A**2 * (1 + (X * X + Y * Y) / A**2)**(-B); k = m - m.mean(); fm = fftconvolve(dd, (k / (k * m).sum())[::-1, ::-1], mode='same')
        sk = f"{D}rings.v3.skycell.{q['projcell']}.{int(q['subcell']):03d}.stk.i.unconv.fits"; h = next(h for h in fits.open(sk) if h.header.get('NAXIS') == 2 and h.data is not None); S = h.data[s].astype(float); hh = h.header
        if hh.get('BSOFTEN') is not None: S = hh['BOFFSET'] + hh['BSOFTEN'] * 2 * np.sinh(S * np.log(10) / 2.5)
        S = np.where(np.isfinite(S), S, 0).astype('f4').copy(order='C'); sb = sep.Background(S, bw=64, bh=64); _, seg = sep.extract(S - sb.back(), 2., err=sb.globalrms, minarea=5, segmentation_map=True); yy, xx = np.mgrid[-6:7, -6:7]; M = binary_dilation(seg > 0, structure=xx**2 + yy**2 <= 36) | binary_dilation(bad, iterations=4)
        v = fm[~M]; sd = 1.4826 * np.median(abs(v - np.median(v))); mid = Time(H['MJD-OBS'] + H['EXPTIME'] / 172800, format='mjd').isot; hd = H.copy(); hd['CRPIX1'] -= x0; hd['CRPIX2'] -= y0
        return dict(q, fm=(fm - np.median(v)).astype('f4'), M=M, sd=float(sd), zp=25 + 2.5 * np.log10(H['EXPTIME']), w=WCS(hd), mid=mid, fwhm=float(F * .25), tail=float((abs(v - np.median(v)) > 4 * sd).mean()))
    except StopIteration: return dict(q, why='no image')
    except Exception as e: return dict(q, why=repr(e)[:80])
if __name__ == '__main__' and sys.argv[1] == 'sum':
    from multiprocessing import Pool
    with Pool(3) as p: I = p.map(load, L)
    print('usable', sum('fm' in q for q in I), 'of', len(I), {q['why'] for q in I if 'why' in q}); I = [q for q in I if 'fm' in q]; seen = {}
    s, f = pred.fit('A13'); p0, _, cov = f; Dg = 1 / np.sqrt(np.diag(cov)); W_, U = np.linalg.eigh(cov * np.outer(Dg, Dg)); ax = U[:, -1] * np.sqrt(W_[-1]) / Dg; ts = np.arange(-6, 6.01, .1); u = [q['mid'] for q in I]; T = {}
    for t in ts: ra, de, _ = pred.at(s, (p0 + t * ax, 0, cov), u, ['F51'] * len(u)); T[t] = (ra, de)
    ra0, de0 = T[min(ts, key=abs)]; print('step of 1 sigma moves the place by (arcsec)', [(q['mid'][:10], round(float(np.hypot((T[ts[70]][0][i] - ra0[i]) * np.cos(np.radians(de0[i])), T[ts[70]][1][i] - de0[i]) * 3600), 2)) for i, q in enumerate(I)][::25])
    for i, q in enumerate(I): x, y = q['w'].all_world2pix(np.array([T[t][0][i] for t in ts]), np.array([T[t][1][i] for t in ts]), 0); q['x'], q['y'] = x, y; q['E'] = 10**(-.4 * (MAG[q['filter']] + q['dmag'] - q['zp']))
    best = {}                      # an exposure that lies on two cells is used once
    for i, q in enumerate(I): k = (q['filter'], q['mjd']); best[k] = i if k not in best or q['sd'] / q['E'] < I[best[k]]['sd'] / I[best[k]]['E'] else best[k]
    use = sorted(best.values(), key=lambda i: I[i]['mid']); E = np.array([I[i]['E'] / I[i]['sd'] for i in use]); print('images', len(use), 'expected S/N of the sum if none is masked %.1f' % np.sqrt((E**2).sum()))
    def track(dx, dy, sub=None):
        """dx, dy arcsec east, north: S/N, light ratio, images used, for every t"""
        Z = np.full((len(use), len(ts)), np.nan)
        for n, i in enumerate(use):
            q = I[i]; x, y = q['x'] - dx / .25, q['y'] + dy / .25; a, b = np.round(x).astype(int), np.round(y).astype(int); ok = (a > 15) & (b > 15) & (a < q['fm'].shape[1] - 15) & (b < q['fm'].shape[0] - 15); g = np.zeros(len(ts), bool); g[ok] = ~q['M'][b[ok], a[ok]]
            if g.any(): Z[n, g] = map_coordinates(q['fm'], [y[g], x[g]], order=1) / q['sd']
            if 'CLIP' in os.environ: Z[n, Z[n] > E[n] + 5] = np.nan
        e = np.where(np.isfinite(Z), E[:, None], 0.); m = np.ones(len(use), bool) if sub is None else sub; z = np.nan_to_num(Z); nn = np.sqrt((e[m]**2).sum(0)) + 1e-9; return (z[m] * e[m]).sum(0) / nn, (z[m] * e[m]).sum(0) / nn**2, (e[m] > 0).sum(0), Z, nn
    x = I[0]['w'].pixel_scale_matrix; print('pixel matrix', x * 3600)
    G = [(track(a, b), a, b) for a in (-.5, -.25, 0, .25, .5) for b in (-.5, -.25, 0, .25, .5) if np.hypot(a, b) <= .51]; top = max(G, key=lambda g: g[0][0].max()); (sn, ratio, n, Z, nn), a, b = top; j = int(sn.argmax()); print('BEST S/N %.2f at t = %.1f sigma, across %.2f %.2f, light / expected %.2f, images %d, expected S/N there %.1f' % (sn[j], ts[j], a, b, ratio[j], n[j], nn[j])); c = [g for g in G if g[1] == g[2] == 0][0][0]; print('no step across: S/N along t', [(round(float(t), 1), round(float(v), 1)) for t, v in zip(ts[::5], c[0][::5])])
    yr = np.array([I[i]['mid'][:4] for i in use]); hv = {'2009 to 2012': yr <= '2012', '2013 to 2014': yr > '2012', 'even': np.arange(len(use)) % 2 == 0, 'odd': np.arange(len(use)) % 2 == 1}; hv.update({y: yr == y for y in sorted(set(yr))}); hv.update({b_: np.array([I[i]['filter'] == b_ for i in use]) for b_ in 'griz'}); H_ = {k: track(a, b, m) for k, m in hv.items()}; print({k: ('S/N %.1f' % v[0][j], 'expected %.1f' % v[4][j], 'images %d' % v[2][j]) for k, v in H_.items()})
    rng = np.random.default_rng(3); C = []
    while len(C) < 300:
        r, h = rng.uniform(8, 40), rng.uniform(0, 2 * np.pi); C.append(max(track(r * np.cos(h) + a_, r * np.sin(h) + b_)[0].max() for a_, b_ in ((0, 0), (.4, 0), (-.4, 0), (0, .4), (0, -.4))))
    print('controls: highest %.2f, 95%% %.2f, median %.2f, as high as the best: %d of 300' % (max(C), np.percentile(C, 95), np.median(C), sum(v >= sn[j] for v in C)))
    N = {}
    for n_, i in enumerate(use):
        if np.isfinite(Z[n_, j]): N.setdefault(I[i]['mid'][:10], []).append((E[n_], Z[n_, j], I[i]['filter']))
    NT = {k: dict(sn=round(float(sum(a_ * b_ for a_, b_, _ in v) / np.sqrt(sum(a_**2 for a_, _, _ in v))), 1), expected=round(float(np.sqrt(sum(a_**2 for a_, _, _ in v))), 1), images=len(v), bands=''.join(sorted({c_ for _, _, c_ in v}))) for k, v in N.items()}; print({k: v for k, v in NT.items() if v['expected'] > 2})
    json.dump(dict(best_sn=float(sn[j]), t_sigma=float(ts[j]), across=[a, b], light_ratio=float(ratio[j]), images=int(n[j]), expected_sn=float(nn[j]), parts={k: [round(float(v[0][j]), 2), round(float(v[4][j]), 2), int(v[2][j])] for k, v in H_.items()}, control_max=float(max(C)), control=np.round(C, 2).tolist(), nights=NT, along=[[round(float(t), 1), round(float(v), 2)] for t, v in zip(ts, c[0])]), open(pred.R / 'work/A13_ps1sum.json', 'w'), indent=1)
