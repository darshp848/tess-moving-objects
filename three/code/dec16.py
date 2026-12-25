"""Raw DECam chip -> calibrated: overscan per amplifier, gain, sky flat from the other exposures of the same chip and filter, tie to Gaia. Used for A35 (N23, 2016) and others."""
import os, sys, json, re, numpy as np, warnings; warnings.filterwarnings('ignore')
import dlraw, tie, imgs, ours, path; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from three_test import test; from scipy.ndimage import median_filter
S = os.environ['S']
def sec(t): a, b, c, d = map(int, re.findall(r'\d+', t)); return slice(c - 1, d), slice(a - 1, b)
def read(ref, e):
    """electrons, bad mask, WCS of the trimmed chip, header"""
    hs = fits.open(dlraw.get(ref, e, 0, 0)); x = [y for y in hs if y.data is not None][0]; h = hs[0].header.copy(); [h.set(k, v) for k, v in x.header.items() if k and k not in ('COMMENT', 'HISTORY')]; d = x.data.astype('f4'); o = np.zeros((4096, 2048), 'f4'); b = np.zeros(o.shape, bool); g = []; X0 = min(sec(h['DATASECA'])[1].start, sec(h['DATASECB'])[1].start); Y0 = sec(h['DATASECA'])[0].start
    for a in 'AB':
        ds, bs = sec(h['DATASEC' + a]), sec(h['BIASSEC' + a]); r = slice(max(ds[0].start, bs[0].start), min(ds[0].stop, bs[0].stop)); v = np.median(d[ds[0], bs[1]], 1); v = median_filter(v, 51); ga = float(h['GAIN' + a]); y, xx = slice(ds[0].start - Y0, ds[0].stop - Y0), slice(ds[1].start - X0, ds[1].stop - X0); o[y, xx] = (d[ds] - v[:, None]) * ga; b[y, xx] = d[ds] > min(float(h.get('SATURAT' + a, 45000)), 45000)
    w = WCS(h); w.wcs.crpix = w.wcs.crpix - [X0, Y0]; b[:15] = b[-15:] = True; b[:, :15] = b[:, -15:] = True; return o, b, w, h
def flat(L, skip):
    """median of the other exposures, each divided by its sky"""
    A = [np.where(b, np.nan, d) / np.nanmedian(d) for k, (d, b, w, h) in L.items() if k != skip]; f = np.nanmedian(A, 0); return np.where(np.isfinite(f) & (f > .5) & (f < 1.5), f, np.nan), len(A)
def hot(d, bad, sig):
    """cosmic rays: far sharper than a star"""
    import sep; b = sep.Background(np.where(bad, np.median(d), d).astype('f4').copy(order='C'), bw=64, bh=64); a = d - b.back(); m = median_filter(a, 5); n = b.globalrms; r = a - m; c = (r > 6 * n) & (r > 1.2 * np.maximum(m, 0) + 6 * n) & (m < 60 * n); return c
def chip(L, k, zp, G=None):
    d, b, w, h = L[k]; f, n = flat(L, k); v = d / f; bad = b | ~np.isfinite(v); v = np.where(bad, 0, v).astype('f4'); mid = Time(h['DATE-OBS']).mjd + float(h['EXPTIME']) / 172800; C = tie.make(k, v, bad, w, float(h['EXPTIME']), mid, zp, .2626, 1., 1, 60, G); c = hot(v, bad, C.sig); nh = int(c.sum())
    if c.any(): v2 = v.copy(); C = tie.make(k, v2, bad | c, w, float(h['EXPTIME']), mid, zp, .2626, 1., 1, 60, G)
    C.nhot = nh; C.sky_e = float(np.median(v[~bad])); C.raw = v; return C
def zero_g(C, off=-.05):
    """VR zero point from Gaia G (VR = G + off for ordinary stars; rough, 0.1 mag)"""
    z = []
    for (x, y), m in zip(C.pix(C.G_[:, 0], C.G_[:, 1]), C.G_[:, 2]):
        if 17.5 < m < 20 and 20 < x < C.a.shape[1] - 20 and 20 < y < C.a.shape[0] - 20: z.append(m + off + 2.5 * np.log10(max(float(np.nanmax(np.nan_to_num(C.sn[int(y) - 3:int(y) + 5, int(x) - 3:int(x) + 5], nan=.1))), .1) * C.sd / C.flux1 / C.exp))
    z = np.array(z); return float(np.median(z)), float(1.4826 * np.median(abs(z - np.median(z)))), len(z)
if __name__ == '__main__':
    O = json.load(open(sys.argv[1])); K = 'A35'; J = json.load(open('../positions.json')); h0, _ = path.H0(K, O[K], J); refs = ['c4d_160901_020207_ori', 'c4d_160901_020914_ori', 'c4d_160901_021627_ori', 'c4d_160902_024222_ori', 'c4d_160902_025434_ori', 'c4d_160904_010039_ori', 'c4d_160905_010032_ori', 'c4d_160905_010858_ori', 'c4d_160905_011729_ori']; from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as p: list(p.map(lambda r: dlraw.get(r, 55, 327.2, -29.5), refs))
    L = {r: read(r, 55) for r in refs}; print({k: (round(float(np.median(v[0]))), v[3]['EXPTIME'], v[3]['EXTNAME']) for k, v in L.items()}, flush=True); T = ['c4d_160901_020914_ori', 'c4d_160902_025434_ori', 'c4d_160905_010858_ori']; G = tie.gaia(327.24, -29.50, .3); C = {}
    for k in T: C[k] = chip(L, k, 25., G); z = zero_g(C[k]); C[k].zp = z[0]; print(k, 'mid', Time(C[k].mjd, format='mjd').isot, 'fwhm %.2f' % C[k].fwhm, 'zp %.2f +- %.2f (%d)' % z, 'lim5 %.2f' % (C[k].zp - 2.5 * np.log10(5 * C[k].sd / C[k].flux1 / C[k].exp)), 'gaia', C[k].nt, C[k].s.round(3), 'shift', C[k].pre * .26, 'sky e', round(C[k].sky_e), 'rays', C[k].nhot, flush=True)
    import pickle; pickle.dump({k: (c.name, c.mjd, c.raw, c.bad, c.exp, c.zp) for k, c in C.items()}, open(S + '/q/dec16.pkl', 'wb'))
    for k in T:
        q = path.geom(O[K], [C[k].mjd + 2400000.5], 'W84')[0]; r = test(C[k], q, max(1.5, 6 * q['long']), 1.5, h0 + q['dm'], [C[j] for j in T if j != k], 'VR', n=300); s = r.pop('sources'); print(k, 'place %.6f %.6f' % (q['ra'], q['dec']), json.dumps(r)); [print('    ', json.dumps(z)) for z in s]
