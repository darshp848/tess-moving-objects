"""A35 in raw OmegaCAM frames (three/pred/A35.md). Which chip holds the place, cut a piece, overscan off, tie to Gaia, measure. vst.py ORBITS.json where|look"""
import os, sys, glob, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import tie, ours; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
S = os.environ['S']; O = json.load(open(sys.argv[1]))['A35']; F = sorted(glob.glob(S + '/eso/*.fz'))
def frame(f):
    h = fits.open(f); h0 = h[0].header; mjd = float(h0['MJD-OBS']) + float(h0['EXPTIME']) / 172800; q = ours.place(O, [mjd + 2400000.5], 'X11')[0]; best = []
    for x in h[1:]:
        k = x.header
        if 'CRVAL1' not in k: continue
        X, Y = map(float, WCS(k).all_world2pix(q['ra'], q['dec'], 0)); nx, ny = k['NAXIS1'], k['NAXIS2']; best.append((min(X, nx - X, Y, ny - Y), x.name, X, Y, nx, ny))
    return h, h0, mjd, q, sorted(best, reverse=True)
if sys.argv[2:3] == ['where']:
    for f in F:
        h, h0, mjd, q, b = frame(f); print(Time(mjd, format='mjd').isot, h0.get('HIERARCH ESO INS FILT1 NAME'), h0['EXPTIME'], 'place %.6f %.6f' % (q['ra'], q['dec']), [(n, round(X), round(Y), nx, ny, 'edge %.0f' % e) for e, n, X, Y, nx, ny in b[:2]], h0.get('HIERARCH ESO TEL AMBI FWHM START'))
    k = h[b[0][1]].header; print({a: k.get(a) for a in ('CRVAL1', 'CD1_1', 'CD1_2', 'CD2_2', 'CTYPE1', 'HIERARCH ESO DET OUT1 PRSCX', 'HIERARCH ESO DET OUT1 OVSCX', 'HIERARCH ESO DET OUT1 PRSCY', 'HIERARCH ESO DET OUT1 OVSCY', 'HIERARCH ESO DET OUT1 GAIN', 'HIERARCH ESO DET OUT1 CONAD', 'HIERARCH ESO DET OUT1 NX', 'BITPIX')})
def raw(h, name):
    x = h[name]; d = x.data.astype('f4'); ny, nx = d.shape; o = np.median(np.c_[d[:, 5:43], d[:, -43:-5]], 1); from scipy.ndimage import median_filter; d -= median_filter(o, 31)[:, None]; b = np.ones(d.shape, bool); b[4:4100, 52:2092] = False; return d, b | (d > 50000) | (d <= 0), WCS(x.header)
def ps1(ra, de, r=.12, band='i'):
    import requests, csv, io; f = f'{S}/gaia/ps1_{ra:.2f}_{de:.2f}_{r}.csv'
    if not os.path.exists(f): open(f, 'w').write(requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': ra, 'dec': de, 'radius': r, 'nDetections.gte': 4, 'pagesize': 20000, 'columns': '[raMean,decMean,' + ','.join(f'{b}MeanPSFMag,{b}MeanKronMag,{b}MeanPSFMagErr' for b in 'griz') + ']'}, headers=tie.UA, timeout=60).text)
    R = [q for q in csv.DictReader(open(f))]; return np.array([[float(q['raMean']), float(q['decMean']), float(q[band + 'MeanPSFMag']), float(q[band + 'MeanKronMag'])] for q in R if q.get(band + 'MeanPSFMag') not in (None, '', 'null')])
def zero(C, P):
    """Zero point (counts per second) for the filter-peak magnitudes, from Pan-STARRS stars."""
    z = []
    for (x, y), m, k in zip(C.pix(P[:, 0], P[:, 1]), P[:, 2], P[:, 3]):
        if not (16.5 < m < 20 and abs(m - k) < .08 and 15 < x < C.a.shape[1] - 15 and 15 < y < C.a.shape[0] - 15): continue
        v = np.nanmax(C.sn[int(y) - 3:int(y) + 5, int(x) - 3:int(x) + 5]); z.append(m + 2.5 * np.log10(max(v, .1) * C.sd / C.flux1 / C.exp))
    z = np.array(z); z = z[np.isfinite(z)]; m = np.median(z); return float(m), float(1.4826 * np.median(abs(z - m))), len(z)
if sys.argv[2:3] == ['look']:
    R = []; U = {}
    for n, f in enumerate(F):
        h, h0, mjd, q, b = frame(f); U[n] = (h, h0, mjd, q, b)
    data = {n: raw(u[0], u[4][0][1]) for n, u in U.items()}; G0 = tie.gaia(332.76, -28.48, .16)
    for n, (h, h0, mjd, q, b) in U.items():
        d, bad, w = data[n]; name = b[0][1]; ot = [m for m in U if m != n and U[m][4][0][1] == name]; V = {'plain': d}
        if len(ot) >= 3: fl = np.median([np.where(data[m][1], np.nan, data[m][0]) / np.nanmedian(np.where(data[m][1], np.nan, data[m][0])) for m in ot], 0); V['flat'] = np.where(np.isfinite(fl) & (fl > .5), d / fl, 0)
        X, Y = b[0][2:4]; x0, x1, y0, y1 = int(max(52, X - 900)), int(min(2092, X + 900)), int(max(0, Y - 900)), int(min(4100, Y + 900)); cut = (slice(y0, y1), slice(x0, x1)); best = None
        for k, v in V.items():
            try: C = tie.make(f'vst{n+1}-{name[-3:]}-{k}', np.ascontiguousarray(v[cut]), np.ascontiguousarray((bad | (v <= 0))[cut]), w.slice(cut), float(h0['EXPTIME']), mjd, 25., .2134, 2.17, 1, 60, G0)
            except Exception as e: print(n, k, 'failed', repr(e)[:200]); continue
            z = zero(C, ps1(round(q['ra'], 2), round(q['dec'], 2), .3)); C.zp = z[0]; C.lim5 = C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp); print(C.name, 'fwhm %.2f zp %.2f +- %.2f (%d) lim5 i %.2f gaia %d scatter %s shift %s' % (C.fwhm, *z, C.lim5, C.nt, C.s.round(3), C.B[0].round(2)), flush=True)
            if best is None or C.lim5 > best.lim5: best = C
        if best is None: continue
        C = best; R.append((C, q)); x, y = C.pix(q['ra'], q['dec'])[0]; print('  uses', C.name, 'place at pixel %.1f %.1f' % (x, y), 'S/N at the place %.1f' % (C.at(q['ra'], q['dec'], .25) or -9), 'highest in 1.5": %s' % C.at(q['ra'], q['dec'], 1.5))
        if C.at(q['ra'], q['dec'], 1.) is None: print('  place masked or off'); R.pop(); continue
        i, j = int(round(x)), int(round(y)); Z = np.nan_to_num(C.sn[max(j - 9, 0):j + 10, max(i - 9, 0):i + 10], nan=-9); p = np.unravel_index(Z.argmax(), Z.shape); m = tie.measure(C, p[1] + max(i - 9, 0), p[0] + max(j - 9, 0), 'i')
        if m: m['dE'], m['dN'] = round((m['ra'] - q['ra']) * np.cos(np.radians(q['dec'])) * 3600, 2), round((m['dec'] - q['dec']) * 3600, 2); print('  source', m)
    import pickle; rf = []
    import imgs; from three_test import test
    for c in sys.argv[3:]:
        try: D = imgs.Chip(c, 25.); rf.append(D); print('other night', c, D.mjd, 'S/N there', D.at(R[0][1]['ra'], R[0][1]['dec'], 1.), 'fwhm %.2f' % D.fwhm)
        except Exception as e: print(c, repr(e)[:80])
    for C, q in R: print(C.name, json.dumps(test(C, q, 1.5, 1.5, 22.35, rf, 'i')))
