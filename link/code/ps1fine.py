"""A14 in single Pan-STARRS r warps: fine measurement. Star shape from stars of the cut (Moffat), sub-pixel fit, errors from planted copies, tie to the Pan-STARRS DR2 mean
catalog (itself on Gaia) and to Gaia if a list is on disk, scatter from blank places, the place on other nights, control places."""
import json, sys, numpy as np, sep, os, glob
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
C = np.genfromtxt('/tmp/w/ps1cat13.csv', delimiter=',', names=True); AS = 3600.
def load(n, ra, dec, h=700):
    H = next(x for x in fits.open(f'/tmp/w/warp/rings.v3.skycell.{n}.fits') if x.header.get('NAXIS') == 2 and x.data is not None); hd = H.header.copy(); a, b = [int(round(float(v))) for v in WCS(hd).all_world2pix(ra, dec, 0)]; x1, y1 = max(0, a - h), max(0, b - h); d = H.data[y1:b+h, x1:a+h].astype(float); hd['CRPIX1'] -= x1; hd['CRPIX2'] -= y1; f = dict(n=n, w=WCS(hd), exp=float(hd['EXPTIME']), mjd=float(hd['MJD-OBS'])); f['bad'] = bad = ~np.isfinite(d)
    dd = np.where(bad, 0, d).astype(np.float32).copy(order='C'); b = sep.Background(dd, mask=bad, bw=64, bh=64); dd = dd - b.back(); dd[bad] = 0; f['rms'] = b.globalrms; f['ob'] = ob = sep.extract(dd, 4, err=b.globalrms, mask=bad); f['d'] = dd.astype(float)
    k = (C['raMean'] > 0) & (abs(C['rMeanPSFMag'] - C['rMeanKronMag']) < .1); x, y = f['w'].all_world2pix(C['raMean'][k], C['decMean'][k], 0); cat = np.c_[x, y, C['raMean'][k], C['decMean'][k], C['rMeanPSFMag'][k]]; in_ = (x > 30) & (y > 30) & (x < d.shape[1] - 30) & (y < d.shape[0] - 30); cat = cat[in_]; j, q = cKDTree(np.c_[ob['x'], ob['y']]).query(cat[:, :2]); cat = cat[j < 2]; yy, xx = np.mgrid[-12:13, -12:13]; P = []
    for c in cat[np.argsort(cat[:, 4])]:
        if not 15.5 < c[4] < 18.8: continue
        a, b = int(round(c[0])), int(round(c[1])); t = f['d'][b-12:b+13, a-12:a+13]
        if bad[b-12:b+13, a-12:a+13].any(): continue
        z = least_squares(lambda p: ((p[0] * (1 + ((xx-p[1])**2 + (yy-p[2])**2) / p[3]**2)**(-p[4]) - t) / f['rms']).ravel(), [t.max(), 0, 0, 2.5, 3], bounds=([0, -3, -3, .8, 1.5], [np.inf, 3, 3, 12, 8]), loss='soft_l1'); P.append(z.x[3:5])
    f['A'], f['B'] = np.median(P, 0); f['npsf'] = len(P); f['fwhm'] = 2 * f['A'] * np.sqrt(2**(1/f['B']) - 1); f['cat'] = cat; return f
def psf(f, x, y, s=1.): A = f['A'] * s; B = f['B']; return (B-1) / np.pi / A**2 * (1 + (x*x + y*y) / A**2)**(-B)
def cut(f, x, y, R): a, c = int(round(x)), int(round(y)); Y, X = np.mgrid[c-R:c+R+1, a-R:a+R+1]; return X, Y, f['d'][c-R:c+R+1, a-R:a+R+1], ~f['bad'][c-R:c+R+1, a-R:a+R+1]
def amp(f, x, y, s=1., d=None, k2=None):
    R = max(5, int(1.4 * f['fwhm'])); X, Y, t, k = cut(f, x, y, R); 
    if t.shape != (2*R+1, 2*R+1) or k.mean() < .85: return np.nan, np.nan
    if k2 is not None: k = k & k2
    m = psf(f, X - x, Y - y, s)[k]; m0 = m - m.mean(); F = (t[k] * m0).sum() / (m0 * m0).sum(); r = t[k] - F * m; return F, ((r - r.mean())**2).sum()
def fitc(f, x, y, width=False):
    best = max(((amp(f, x + a, y + c)[0], x + a, y + c) for a in np.arange(-6, 6.1, .5) for c in np.arange(-6, 6.1, .5) if np.hypot(a, c) <= 6), key=lambda t: t[0] if np.isfinite(t[0]) else -9e9); return refine(f, *best[1:], width)
def refine(f, x, y, width=False):
    from scipy.optimize import minimize; p0 = [x, y] + ([1.] if width else []); z = minimize(lambda p: amp(f, p[0], p[1], abs(p[2]) if width else 1.)[1] / f['rms']**2 if np.hypot(p[0]-x, p[1]-y) < 3 and (not width or .2 < abs(p[2]) < 4) else 1e9, p0, method='Nelder-Mead', options=dict(xatol=.01, fatol=.01)); return (*z.x, amp(f, z.x[0], z.x[1])[0])
def run(n, ra, dec):
    f = load(n, ra, dec); x0, y0 = map(float, f['w'].all_world2pix(ra, dec, 0)); rng = np.random.default_rng(4); seg = np.zeros(f['d'].shape, bool); o = f['ob']; o = o[(o['a'] > 0) & (o['b'] > 0)]; sep.mask_ellipse(seg, o['x'], o['y'], o['a'], o['b'], o['theta'], r=3.5); T = cKDTree(f['cat'][:, :2]); pl = []
    while len(pl) < 500:
        a, c = rng.uniform(25, seg.shape[1]-25), rng.uniform(25, seg.shape[0]-25)
        if not seg[int(c)-3:int(c)+4, int(a)-3:int(a)+4].any() and np.hypot(a-x0, c-y0) > 15 and np.isfinite(amp(f, a, c)[0]) and T.query([a, c])[0] > 16: pl.append((a, c))
    b = np.array([amp(f, *p)[0] for p in pl]); sd = max(1.4826 * np.median(abs(b - np.median(b))), np.std(b[abs(b - np.median(b)) < 4 * 1.4826 * np.median(abs(b - np.median(b)))])); f['sd'] = sd
    ctl = [(fitgrid(f, *p) - np.median(b)) / sd for p in pl]; x, y, F = fitc(f, x0, y0); w = refine(f, x, y, True); R = max(5, int(1.4 * f['fwhm'])); X, Y, t, k = cut(f, x, y, R); m = psf(f, X - x, Y - y); res = (t - F * m) / f['rms']; core = np.hypot(X-x, Y-y) <= f['fwhm']; k2 = np.ones(t.shape, bool); k2[np.unravel_index(np.argmax(np.where(core, t, -9e9)), t.shape)] = False; Fno = amp(f, x, y, 1., None, None if k.all() is False else k2)[0]
    e, W = [], []
    for a, c in pl[:120]:
        q = rng.uniform(-.5, .5, 2); a, c = a + q[0], c + q[1]; i, j = int(round(a)), int(round(c)); s = np.s_[j-12:j+13, i-12:i+13]; old = f['d'][s].copy()
        if old.shape != (25, 25): continue
        YY, XX = np.mgrid[j-12:j+13, i-12:i+13]; f['d'][s] += F * psf(f, XX - a, YY - c); z = refine(f, a + rng.uniform(-.7, .7), c + rng.uniform(-.7, .7)); e.append((z[0] - a, z[1] - c)); W.append(abs(refine(f, a, c, True)[2])); f['d'][s] = old
    e = np.array(e); cen = 1.4826 * np.median(abs(e - np.median(e, 0)), 0) * .25; ce = np.minimum(np.std(e, 0) * .25, 1.5 * cen); cen = np.maximum(cen, ce)
    S = [];
    for c in f['cat']:
        if 15.5 < c[4] < 20.2: z = refine(f, c[0], c[1]); S.append((z[0], z[1], c[2], c[3], c[4], z[2]))
    S = np.array(S); r, d = f['w'].all_pix2world(S[:, 0], S[:, 1], 0); dE, dN = (S[:, 2] - r) * np.cos(np.radians(d)) * AS, (S[:, 3] - d) * AS; g = np.hypot(dE - np.median(dE), dN - np.median(dN)) < .15; A = np.c_[np.ones(len(S)), (S[:, 0] - x) / 1000, (S[:, 1] - y) / 1000]; ce, cn = [np.linalg.lstsq(A[g], v[g], rcond=None)[0] for v in (dE, dN)]; sc = [float(np.std((v - A @ q)[g])) for v, q in ((dE, ce), (dN, cn))]; te = [s * np.sqrt(np.linalg.inv(A[g].T @ A[g])[0, 0]) for s in sc]; R_, D_ = f['w'].all_pix2world(x, y, 0); D = float(D_) + cn[0] / AS; RA = float(R_) + ce[0] / AS / np.cos(np.radians(D)); zp = np.median(S[g][:, 4] + 2.5 * np.log10(np.maximum(S[g][:, 5], 1e-9)))
    mid = Time(f['mjd'] + f['exp'] / 172800, format='mjd').isot; rms = [float(np.sqrt(cen[i]**2 + te[i]**2 + .02**2)) for i in (0, 1)]
    return dict(image=n, utc_mid=mid + 'Z', ra_deg=RA, dec_deg=D, rms_ra=rms[0], rms_dec=rms[1], sn=float((F - np.median(b)) / sd), sn_without_brightest_pixel=float(Fno / sd), width=float(abs(w[2])), planted_width_95=[float(v) for v in np.percentile(W, [2.5, 97.5])], max_residual_sigma=float(res[core].max()), masked_in_core=int((~k)[core].sum()), n_stars=int(g.sum()), tie_scatter=sc, tie_shift=[float(ce[0]), float(cn[0])], centroid=[float(v) for v in cen], fwhm=float(f['fwhm'] * .25), exptime=f['exp'], mag=float(zp - 2.5 * np.log10(F)), mag_err=float(1.0857 * sd / F), off=[float((RA - ra) * np.cos(np.radians(D)) * AS), float((D - dec) * AS)], control_frac_5=float(np.mean(np.array(ctl) >= 5)), n_control=len(ctl), zp=float(zp), edge_px=float(min(x, y, seg.shape[1]-x, seg.shape[0]-y))), f
def fitgrid(f, x, y): return np.nanmax([amp(f, x + a, y + c)[0] for a in np.arange(-6, 6.1, 1.) for c in np.arange(-6, 6.1, 1.) if np.hypot(a, c) <= 6])
def elsewhere(f, ra, dec, mag, zp, sd):
    x, y = map(float, f['w'].all_world2pix(ra, dec, 0)); 
    if not (20 < x < f['d'].shape[1]-20 and 20 < y < f['d'].shape[0]-20): return None
    v = [amp(f, x + a, y + c)[0] for a in np.arange(-4, 4.1, .5) for c in np.arange(-4, 4.1, .5) if np.hypot(a, c) <= 4]; return None if np.isnan(v).mean() > .5 else dict(sn_max=float(np.nanmax(v) / sd), would_be=float(10**(-.4 * (mag - zp)) / sd))
def job(a):
    n, ra, dec = a; r, f = run(n, ra, dec); r['others'] = {}
    for m in OTH:
        if n.split('_')[0] in m: continue
        try: g = load(m, ra, dec, 400); sd = 1.4826 * np.nanmedian(abs(np.array([amp(g, *p)[0] for p in np.random.default_rng(1).uniform(30, min(g['d'].shape) - 30, (400, 2))]))); k = (g['cat'][:, 4] > 15.5) & (g['cat'][:, 4] < 19); z = np.median([c[4] + 2.5 * np.log10(max(amp(g, c[0], c[1])[0], 1e-9)) for c in g['cat'][k]]); r['others'][m] = elsewhere(g, r['ra_deg'], r['dec_deg'], r['mag'], z, sd)
        except Exception as e: r['others'][m] = repr(e)[:80]
    return r
OTH = ['2019.020.wrp.r.' + n for n in ('56210_56101', '56226_52271', '56226_53380', '56290_38394', '56621_30487', '56621_31634', '56625_33502', '56625_34659', '56972_34352')]
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    L = [q for q in json.load(open('/tmp/w/q/A14_ps1_meas.json')) if '2019.020.wrp.r' in q['product']]; J = [(q['product'].split('skycell.')[-1][:-5], q['ra'], q['dec']) for q in L]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, J))
    json.dump(R, open('link/work/A14_ps1.json', 'w'), indent=1)
    for r in R: print({k: (round(v, 3) if isinstance(v, float) else [round(float(a), 3) for a in v] if isinstance(v, list) else v) for k, v in r.items() if k != 'others'}); print('   other nights', {k[-11:]: (v if not isinstance(v, dict) else [round(v['sn_max'], 1), round(v['would_be'], 1)]) for k, v in r['others'].items()})
