"""g - r of A36 in the DECam image pairs of 2017 (and g of 2016) against Pan-STARRS stars on the chip, with a colour term, to compare with B - R of 2001. decam_colour.py OUT.json"""
import os, sys, json, csv, io, numpy as np, warnings; warnings.filterwarnings('ignore')
import requests, sep, measure3 as M; from astropy.io import fits; from astropy.wcs import WCS
S = os.environ['S']; P = {'decam-660462-N26': ('r', 342.9779406, 8.3312243), 'decam-660463-N26': ('g', 342.9779167, 8.3312362), 'decam-661964-N27': ('r', 342.9221617, 8.3324804), 'decam-661967-N27': ('g', 342.9220668, 8.3324730), 'decam-562820-N10': ('g', 341.8656404, 7.3548263)}; out = {}
def ps(ra, de):
    f = f'{S}/dl/ps1_{ra:.2f}.csv'
    if not os.path.exists(f):
        r = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': ra, 'dec': de, 'radius': .13, 'nDetections.gte': 8, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,gMeanPSFMagErr,rMeanPSFMagErr,iMeanKronMag]', 'pagesize': 40000}, headers={'User-Agent': 'astro-research-client/1.0'}, timeout=120); r.raise_for_status(); open(f, 'w').write(r.text)
    T = np.array([[float(v or -999) for v in x] for x in list(csv.reader(open(f)))[1:]]); a, d, g, r, i, eg, er, ik = T.T; return T[(r > 16.5) & (r < 20.8) & (g > 0) & (g < 21.7) & (i > 0) & (abs(i - ik) < .08) & (eg > 0) & (eg < .05) & (er > 0) & (er < .04)]
for n, (b, ra, de) in P.items():
    T = ps(ra, de); d = fits.open(f'{S}/img/{n}.image.fits')[1]; bad = fits.open(f'{S}/img/{n}.dq.fits')[1].data != 0; w = WCS(d.header); im = d.data.astype(np.float32).copy(order='C'); im -= sep.Background(im, mask=bad, bw=96, bh=96).back(); im = im.astype(float); im[bad] = np.nan; X = w.all_world2pix(T[:, :2], 0); ny, nx = im.shape; k = (X[:, 0] > 30) & (X[:, 0] < nx - 30) & (X[:, 1] > 30) & (X[:, 1] < ny - 30); T, X = T[k], X[k]
    W = [M.gfit(im, *x, 2., free=True) for x in X]; sig = float(np.median([q['sig'] for q in W if q])); px, py = w.all_world2pix([[ra, de]], 0)[0]
    def fl(x, y, rad):
        q = M.gfit(im, x, y, sig)
        if not q: return np.nan
        if rad == 0: return q['flux']
        i, j = int(round(x)), int(round(y)); c = im[j - 20:j + 21, i - 20:i + 21]
        if c.shape != (41, 41): return np.nan
        yy, xx = np.mgrid[-20:21, -20:21]; r = np.hypot(xx, yy); c = np.nan_to_num(c - np.nanmedian(c[(r > 13) & (r < 20)])); return float(sep.sum_circle(c.astype(np.float32).copy(order='C'), [q['x'] - i + 20], [q['y'] - j + 20], rad, subpix=5)[0][0])
    for rad in (0, 4.):
        F = np.array([fl(*x, rad) for x in X]); m = T[:, 2 if b == 'g' else 3]; col = T[:, 2] - T[:, 3]; z = m + 2.5 * np.log10(np.where(F > 0, F, np.nan)); k = np.isfinite(z) & (col > .2) & (col < 1.3); k &= abs(z - np.nanmedian(z[k])) < .3
        for _ in range(5): A = np.c_[np.ones(k.sum()), col[k] - .5]; c = np.linalg.lstsq(A, z[k], rcond=None)[0]; r = z - c[0] - c[1] * (col - .5); s = 1.4826 * np.median(abs(r[k])); k &= abs(r) < 3 * s
        rng = np.random.default_rng(1); bl = []
        while len(bl) < 150:
            u, v = px + rng.uniform(-300, 300), py + rng.uniform(-300, 300); i, j = int(u), int(v)
            if not (30 < u < nx - 30 and 30 < v < ny - 30): continue
            c_ = im[j - 20:j + 21, i - 20:i + 21]; yy, xx = np.mgrid[-20:21, -20:21]; rr = np.hypot(xx, yy); sd = 1.4826 * np.nanmedian(abs(c_ - np.nanmedian(c_)))
            if np.isnan(c_).any() or c_[rr < 8].max() > 4.5 * sd: continue
            c_ = c_ - np.median(c_[(rr > 13)]); G = np.exp(-rr**2 / 2 / sig**2); q = rr < 2.5 * sig + 1; bl.append(((c_ * G)[q]).sum() / (G[q]**2).sum() * 2 * np.pi * sig**2 if rad == 0 else c_[rr <= rad].sum())
        f0 = fl(px, py, rad); ns = 1.4826 * np.median(abs(np.array(bl) - np.median(bl))); out[f'{n}|{rad}'] = dict(band=b, inst=float(-2.5 * np.log10(f0)), zp=float(c[0]), ct=float(c[1]), stars=int(k.sum()), scatter=float(s), sn=float(f0 / ns), mag_gr0p5=float(-2.5 * np.log10(f0) + c[0]), err=float(1.0857 * ns / f0)); print(n, rad, out[f'{n}|{rad}'], flush=True)
for rad in ('0', '4.0'):
    for a, b_ in (('decam-660462-N26', 'decam-660463-N26'), ('decam-661964-N27', 'decam-661967-N27')):
        r, g = out[f'{a}|{rad}'], out[f'{b_}|{rad}']; x = .5
        for _ in range(50): x = (g['inst'] + g['zp'] + g['ct'] * (x - .5)) - (r['inst'] + r['zp'] + r['ct'] * (x - .5))
        out[f'g-r {a[6:12]} {rad}'] = [x, float(np.hypot(g['err'], r['err']))]; print('g-r', a, rad, round(x, 2), '+-', round(float(np.hypot(g['err'], r['err'])), 2), 'B-R would be %.2f' % (.349 + 1.664 * x + .063 * x * x))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
