"""CFHT R and B of 11 September 2001: brightness of the source against several Pan-STARRS stars with a colour term, movement R to B, defects and ghosts.
cfht_bright.py PRED.json OUT.json"""
import os, sys, json, csv, io, numpy as np, warnings; warnings.filterwarnings('ignore')
import requests, sep, tie, biggaia, measure3 as M
from astropy.io import fits; from astropy.wcs import WCS
S = M.S = os.environ['S']; PRED = json.load(open(sys.argv[1])); RA, DE = 329.366396, -7.578175; out = {}
f = f'{S}/dl/ps1_cfht.csv'
if not os.path.exists(f):
    r = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': 329.33, 'dec': -7.60, 'radius': .16, 'nDetections.gte': 8, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,gMeanPSFMagErr,rMeanPSFMagErr,rMeanKronMag,iMeanKronMag,iMeanPSFMagErr]', 'pagesize': 40000}, headers={'User-Agent': 'astro-research-client/1.0'}, timeout=120); r.raise_for_status(); open(f, 'w').write(r.text)
T = np.array([[float(v or -999) for v in x] for x in list(csv.reader(open(f)))[1:]]); a, d, g, r, i, eg, er, rk, ik, ei = T.T
star = (r > 16) & (r < 21) & (g > 0) & (g < 21.7) & (i > 0) & (abs(i - ik - .0) < .08) & (eg < .06) & (er < .04) & (eg > 0) & (er > 0); T = T[star]; a, d, g, r, i = T[:, :5].T
# Tonry et al. 2012, table 6: Johnson-Cousins from PS1: B = g + .212 + .556 x + .034 x^2 ; R = r - .138 - .108 x - .029 x^2 (x = g - r, AB g r to Vega B R)
x = g - r; B = g + .212 + .556 * x + .034 * x**2; Rc = r - .137 - .108 * x - .029 * x**2; TRUE = dict(B=B, R=Rc); mags = {}; pos = {}
import job3
for n, b in (('cfht-602494', 'R'), ('cfht-602495', 'B')):
    d_, bad = M.load(dict(kind='cfht 12k', name=n, ra=RA, dec=DE))[:2]; im = np.ascontiguousarray(d_, dtype=np.float32); bk = sep.Background(im, mask=bad, bw=96, bh=96); sky = float(np.median(im[~bad])); im = im - bk.back(); C, _ = job3.load(n); X = C.pix(a, d); ny, nx = im.shape; ok = (X[:, 0] > 60) & (X[:, 0] < nx - 60) & (X[:, 1] > 40) & (X[:, 1] < ny - 60); imn = im.astype(float); imn[bad] = np.nan; px, py = C.pix([RA], [DE])[0]
    st = [k for k in np.where(ok)[0]]; W = [M.gfit(imn, *X[k], C.sig, free=True) for k in st]; sig = float(np.median([w['sig'] for w, k in zip(W, st) if w and r[k] < 20])); o = {}
    hw = {}
    def flux(x0, y0, kind):
        i0, j0 = int(round(x0)), int(round(y0))
        if kind == 'gauss': q = M.gfit(imn, x0, y0, sig); return (q['flux'], q['x'], q['y']) if q else (np.nan,) * 3
        q = M.gfit(imn, x0, y0, sig)
        if not q: return (np.nan,) * 3
        rad = kind; yy, xx = np.mgrid[j0 - 20:j0 + 21, i0 - 20:i0 + 21]; c = imn[j0 - 20:j0 + 21, i0 - 20:i0 + 21]
        if c.shape != (41, 41): return (np.nan,) * 3
        rr = np.hypot(xx - q['x'], yy - q['y']); an = c[(rr > 12) & (rr < 20)]; bg = np.nanmedian(an); u = c - bg; fl, _, _ = sep.sum_circle(np.nan_to_num(u).astype(np.float32).copy(order='C'), [q['x'] - (i0 - 20)], [q['y'] - (j0 - 20)], rad, subpix=5); return float(fl[0]), q['x'], q['y']
    for kind in ('gauss', 3.5, 5.0):
        F = np.array([flux(*X[k], kind) for k in st]); sat = np.array([np.nanmax(d_[int(X[k][1]) - 3:int(X[k][1]) + 4, int(X[k][0]) - 3:int(X[k][0]) + 4]) for k in st]); near = np.array([(np.hypot(*(X - X[k]).T) < 25).sum() > 1 for k in st]); m = TRUE[b][st]; col = x[st]; g_ = (F[:, 0] > 0) & (sat < 45000 * 1.6) & ~near & (np.hypot(F[:, 1] - X[st, 0], F[:, 2] - X[st, 1]) < 3); z = m + 2.5 * np.log10(np.maximum(F[:, 0], 1e-9)); k = g_ & (abs(z - np.median(z[g_])) < .5)
        for _ in range(5): A = np.c_[np.ones(k.sum()), col[k] - .5]; c = np.linalg.lstsq(A, z[k], rcond=None)[0]; res = z - c[0] - c[1] * (col - .5); s = 1.4826 * np.median(abs(res[k])); k = g_ & (abs(res) < 3 * s)
        nr = k & (np.hypot(X[st, 0] - px, X[st, 1] - py) < 900); loc = float(np.median(res[nr])); f0, x0, y0 = flux(px, py, kind)
        # noise: the same measure at blank places
        rng = np.random.default_rng(3); bl = []
        while len(bl) < 200:
            u, v = px + rng.uniform(-350, 350), py + rng.uniform(-350, 350); i0, j0 = int(u), int(v)
            if not (30 < u < nx - 30 and 30 < v < ny - 30) or np.nanmax(np.nan_to_num(C.sn[j0 - 8:j0 + 9, i0 - 8:i0 + 9], nan=99)) > 4: continue
            c_ = imn[j0 - 20:j0 + 21, i0 - 20:i0 + 21]; yy, xx = np.mgrid[-20:21, -20:21]; rr = np.hypot(xx, yy); bg = np.nanmedian(c_[(rr > 12) & (rr < 20)])
            if kind == 'gauss': G = np.exp(-rr**2 / 2 / sig**2); q = rr < 2.5 * sig + 1; bl.append(np.nansum(((c_ - bg) * G)[q]) / (G[q]**2).sum() * 2 * np.pi * sig**2)
            else: bl.append(float(sep.sum_circle(np.nan_to_num(c_ - bg).astype(np.float32).copy(order='C'), [20.], [20.], kind, subpix=5)[0][0]))
        ns = 1.4826 * np.median(abs(np.array(bl) - np.median(bl))); inst = -2.5 * np.log10(f0); o[str(kind)] = dict(flux_e=f0, noise_e=float(ns), sn=float(f0 / ns), zp=float(c[0]), colour_term_per_g_minus_r=float(c[1]), stars=int(k.sum()), scatter=float(s), zp_error=float(s / np.sqrt(k.sum())), local_zp_shift=loc, stars_near=int(nr.sum()), inst=float(inst), mag_at_gr_0p5=float(inst + c[0]), mag_local=float(inst + c[0] + loc), mag_err=float(np.hypot(1.0857 * np.sqrt(ns**2 + max(f0, 0)) / f0, s / np.sqrt(max(nr.sum(), 1)))), xy=[x0, y0])
    mags[b] = o; q = o['gauss']; s_, _ = C.sky(q['xy'][0], q['xy'][1]), 0; pos[b] = s_; print(b, 'sky e', round(sky), 'fwhm', round(C.fwhm, 2), json.dumps(o)); out[b] = dict(utc=str(C.mjd), sky_e=sky, methods=o, radec=s_)
    # shape against stars, neighbour pixel values
    fr = M.gfit(imn, *q['xy'], sig, free=True); out[b]['width_rel'] = fr['sig'] / sig; out[b]['ratio'] = fr['ratio']; j0, i0 = int(round(q['xy'][1])), int(round(q['xy'][0])); out[b]['stamp_e'] = np.round(imn[j0 - 5:j0 + 6, i0 - 5:i0 + 6]).tolist(); out[b]['chip_xy'] = q['xy']
    # motion R to B against stars near by: how well do field stars repeat?
    out[b]['star_xy'] = {int(k): C.sky(*flux(*X[k], 'gauss')[1:]) for k in st if np.hypot(X[k][0] - px, X[k][1] - py) < 900 and 18 < r[k] < 21}
mo = np.array([(pos['B'][0] - pos['R'][0]) * np.cos(np.radians(DE)), pos['B'][1] - pos['R'][1]]) * 3600; sR, sB = out['R'].pop('star_xy'), out['B'].pop('star_xy'); D = np.array([[(sB[k][0] - sR[k][0]) * np.cos(np.radians(DE)) * 3600, (sB[k][1] - sR[k][1]) * 3600] for k in sR if k in sB]); D = D[np.hypot(*D.T) < .5]; md = np.median(D, 0); sc = 1.4826 * np.median(abs(D - md), 0); pr = np.array(PRED['motion_R_to_B_EN_arcsec'])
out['motion'] = dict(measured_EN=mo.tolist(), stars_median_EN=md.tolist(), stars_scatter_EN=sc.tolist(), stars=len(D), corrected_for_stars_EN=(mo - md).tolist(), predicted_EN=pr.tolist(), minus_predicted=(mo - md - pr).tolist()); print(out['motion'])
for kind in ('gauss', '3.5', '5.0'):
    R_, B_ = mags['R'][kind], mags['B'][kind]
    for loc in (0, 1):
        gr = .6
        for _ in range(60):
            Rm = R_['inst'] + R_['zp'] + loc * R_['local_zp_shift'] + R_['colour_term_per_g_minus_r'] * (gr - .5); Bm = B_['inst'] + B_['zp'] + loc * B_['local_zp_shift'] + B_['colour_term_per_g_minus_r'] * (gr - .5); br = Bm - Rm   # B - R = .349 + 1.664 x + .063 x^2
            gr = (-1.664 + np.sqrt(1.664**2 - 4 * .063 * (.349 - br))) / (2 * .063)
        e = float(np.hypot(R_['mag_err'], B_['mag_err'])); out[f'colour_{kind}_{"local" if loc else "chip"}'] = dict(R=float(Rm), B=float(Bm), B_minus_R=float(br), error=e, implied_g_minus_r=float(gr)); print(kind, loc, 'R %.2f B %.2f B-R %.2f +- %.2f, g-r %.2f' % (Rm, Bm, br, e, gr))
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=float)
