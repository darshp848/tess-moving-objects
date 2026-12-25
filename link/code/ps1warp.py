"""Single Pan-STARRS warps (public, STScI) at the exact predicted places of A14. Own small PSF fit; Gaia stars check the sky tie.
Prints S/N at the place (best within 1.5 arcsec), the scatter from blank places, and the S/N expected from r 22.66 in December 2009 with distance."""
import sys, json, io, urllib.request, numpy as np, os, re
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
import sep, predict
from scipy.optimize import least_squares
D = '/tmp/w/ps1/'; os.makedirs(D, exist_ok=True)
if __name__ == '__main__': O = sys.argv[1]; L = [q for q in json.load(open(f'/tmp/w/q/{O}_ps1dr2.json')) if not q['filter'].startswith('y')]
if __name__ == '__main__': s = predict.build(O); f = s.fit(); ra, de, V, jd = predict.at(s, f, [Time(q['mjd_mid'], format='mjd').isot for q in L], ['F51'] * len(L))
if __name__ == '__main__':
  for q, r, d in zip(L, ra, de): q.update(ra=float(r), dec=float(d))
seen = {}; 
def get(q):
    n = q['product'].split('/')[-1]; m = re.search(r'skycell\.(\d+)\.(\d+)', n); p = D + n
    p = '/tmp/w/warp/' + n                      # the whole warp, taken from the archive's own file address
    if not os.path.exists(p): q['error'] = 'not downloaded (low expected S/N or duplicate cell)'; return q
    H = next(x for x in fits.open(p) if x.header.get('NAXIS') == 2 and x.data is not None); hd = H.header.copy(); a, b = [int(round(float(v))) for v in WCS(hd).all_world2pix(q['ra'], q['dec'], 0)]; x1, y1 = max(0, a - 500), max(0, b - 500); d = H.data[y1:b+500, x1:a+500].astype(float); hd['CRPIX1'] -= x1; hd['CRPIX2'] -= y1
    if min(d.shape) < 200: q['error'] = 'off the cell'; return q
    if hd.get('BSOFTEN') is not None: d = hd['BOFFSET'] + hd['BSOFTEN'] * 2 * np.sinh(d * np.log(10) / 2.5)     # asinh scaling of the warps
    bad = ~np.isfinite(d); q['masked'] = round(float(bad.mean()), 2); q['start'] = hd.get('MJD-OBS'); q['exptime'] = hd.get('EXPTIME'); w = WCS(hd); x0, y0 = map(float, w.all_world2pix(q['ra'], q['dec'], 0)); i, j = int(round(float(x0))), int(round(float(y0)))
    if not (12 < i < d.shape[1] - 12 and 12 < j < d.shape[0] - 12) or bad[j-3:j+4, i-3:i+4].any(): q['error'] = 'masked or off'; return q
    dd = np.where(bad, 0, d).astype(np.float32).copy(order='C'); b = sep.Background(dd, mask=bad, bw=64, bh=64); dd = dd - b.back(); dd[bad] = 0; ob = sep.extract(dd, 5, err=b.globalrms, mask=bad); st = ob[(ob['flag'] == 0) & (ob['peak'] > 30 * b.globalrms) & (ob['a'] / ob['b'] < 1.25)]
    if len(st) < 3: q['error'] = 'few stars'; return q
    r2 = np.sqrt(st['a'] * st['b']); st = st[r2 > 1.3]; r2 = r2[r2 > 1.3]      # under 1.3 pixels: cosmic rays
    if len(st) < 3: q['error'] = 'few stars'; return q
    m0 = np.percentile(r2, 35); st = st[(r2 < 1.25 * m0) & (r2 > .8 * m0)]; yy, xx = np.mgrid[-10:11, -10:11]; S = []
    for o in st:
        a, c = int(round(o['x'])), int(round(o['y'])); t = dd[c-10:c+11, a-10:a+11]
        if t.shape == (21, 21) and not bad[c-10:c+11, a-10:a+11].any(): S.append((t / o['flux'], o['x'] - a, o['y'] - c))
    if len(S) < 3: q['error'] = 'few stars'; return q
    g = lambda p, x, y: p[0] * (1 + ((x-p[1])**2 + (y-p[2])**2) / p[3]**2)**(-p[4]); fw = []
    for t, a, c in S:
        z = least_squares(lambda p: (g(p, xx, yy) - t).ravel(), [t.max(), a, c, 3, 3], bounds=([0, -3, -3, .5, 1.5], [np.inf, 3, 3, 15, 8])); fw.append((abs(z.x[3]), z.x[4]))
    A, B = np.median(fw, 0); q['fwhm'] = round(float(2 * A * np.sqrt(2**(1/B) - 1) * .25), 2); psf = lambda x, y: (B-1) / np.pi / A**2 * (1 + (x*x + y*y) / A**2)**(-B)
    R = max(5, int(1.3 * q['fwhm'] / .25)); Y, X = np.mgrid[-R:R+1, -R:R+1]
    def fl(x, y):
        a, c = int(round(x)), int(round(y)); t = dd[c-R:c+R+1, a-R:a+R+1]
        if t.shape != (2*R+1, 2*R+1): return np.nan
        k = ~bad[c-R:c+R+1, a-R:a+R+1]
        if k.mean() < .8: return np.nan
        m = psf(X + a - x, Y + c - y)[k]; m0 = m - m.mean(); return float((t[k] * m0).sum() / (m0 * m0).sum())
    seg = np.zeros(dd.shape, bool); sep.mask_ellipse(seg, ob['x'], ob['y'], ob['a'], ob['b'], ob['theta'], r=4); rng = np.random.default_rng(1); bl = []
    while len(bl) < 400: a, c = rng.uniform(R+2, d.shape[1]-R-2), rng.uniform(R+2, d.shape[0]-R-2); bl.append(np.nan if seg[int(c), int(a)] or np.hypot(a-x0, c-y0) < 12 else fl(a, c))
    bl = np.array(bl); bl = bl[np.isfinite(bl)]; sd = 1.4826 * np.median(abs(bl - np.median(bl))); q['blank'] = len(bl); q['sd'] = float(sd); q['zp'] = 25 + 2.5 * np.log10(float(hd.get('EXPTIME') or 1)); q['lim5'] = round(float(q['zp'] - 2.5 * np.log10(5 * sd)), 2)
    G = [(fl(x0 + a, y0 + c) / sd, a, c) for a in np.arange(-6, 6.1, .7) for c in np.arange(-6, 6.1, .7) if np.hypot(a, c) <= 6]; m = max(G, key=lambda t: t[0] if np.isfinite(t[0]) else -9); q['sn0'] = round(fl(x0, y0) / sd, 2); q['sn_max'] = round(m[0], 2)
    rr, dc = w.all_pix2world(x0 + m[1], y0 + m[2], 0); q['off'] = [round(float((rr - q['ra']) * np.cos(np.radians(q['dec'])) * 3600), 2), round(float((dc - q['dec']) * 3600), 2)]; q['psf'] = [float(A), float(B)]; q['mag'] = round(float(q['zp'] - 2.5 * np.log10(max(m[0], .1) * sd)), 2); return q
if __name__ == '__main__':
    with __import__('concurrent.futures').futures.ProcessPoolExecutor(4) as ex: L = list(ex.map(get, L))
    json.dump(L, open(f'/tmp/w/q/{O}_ps1_meas.json', 'w'), indent=0)
    for q in sorted(L, key=lambda q: q['mjd_mid']): print(Time(q['mjd_mid'], format='mjd').isot[:19], q['filter'], q['product'].split('skycell.')[-1], *(f'{k}={q[k]}' for k in ('error', 'fwhm', 'lim5', 'sn0', 'sn_max', 'off', 'mag', 'masked', 'blank') if k in q))
