"""A33 in two raw VR exposures of 20 February 2017 (three/pred/A33.md, prediction 2): chips S5 and S6 of both."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import dlraw, dec16, tie, imgs, ours, path; import three_test as tt; from astropy.time import Time
S = os.environ['S']; O = json.load(open(sys.argv[1])); K = 'A33'; J = json.load(open('../positions.json')); H, _ = path.H0(K, O[K], J); G = tie.gaia(80.9, 9.04, .35); CC = {}
for ref in ('c4d_170220_025053_ori', 'c4d_170220_025354_ori'):
    for e in (43, 42):
        try:
            dlraw.get(ref, e, 0, 0); d, b, w, h = dec16.read(ref, e); ex = float(h['EXPTIME']); mid = Time(h['DATE-OBS']).mjd + ex / 172800; C = tie.make(f'{ref}:{h["EXTNAME"]}', d, b, w, ex, mid, 25., .2626, 1., 1, 60, G); c = dec16.hot(d, b, C.sig); C = tie.make(C.name, d, b | c, w, ex, mid, 25., .2626, 1., 1, 60, G) if c.any() else C; z = dec16.zero_g(C, -.05); C.zp = z[0]; q = path.geom(O[K], [mid + 2400000.5], 'W84')[0]; x, y = C.pix(q['ra'], q['dec'])[0]; CC[C.name] = (C, q)
            print(C.name, 'mid', Time(mid, format='mjd').isot, 'fwhm %.2f' % C.fwhm, 'zp %.2f %.2f %d' % z, 'lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 'gaia', C.nt, C.s.round(3), 'sky %.0f' % np.median(d), 'place at', round(x), round(y), 'sigma', round(q['long'], 1), round(q['pa']), 'expected', round(H + q['dm'], 2), flush=True)
        except Exception as x: print(ref, e, repr(x)[:120], flush=True)
al = np.linspace(-61.3, 61.3, 1201); N = {}
for n, (C, q) in CC.items():
    p = np.radians(q['pa']); X = C.pix(q['ra'] + al * np.sin(p) / 3600 / np.cos(np.radians(q['dec'])), q['dec'] + al * np.cos(p) / 3600); on = np.array([0 < x < C.a.shape[1] and 0 < y < C.a.shape[0] and np.isfinite(C.sn[int(y), int(x)]) for x, y in X]); print(n, 'line on good pixels from %.0f to %.0f arcsec' % (al[on].min(), al[on].max()) if on.any() else 'line not on the chip', 'weight %.2f' % (np.exp(-al[on]**2 / 2 / 10.22**2).sum() / np.exp(-al**2 / 2 / 10.22**2).sum()))
    if not on.any(): continue
    ot = [c for m, (c, _) in CC.items() if c.mjd != C.mjd]; F = []
    x0, y0 = C.pix(q['ra'], q['dec'])[0]; s = tt.passing(C, x0, y0, 61.3, 2.6, q['pa'], H + q['dm'], [], 'V', (.7, 1.4, 1.6)) if 0 < 1 else []
    for m in s: e_, n_ = m['dE'], m['dN']; m['along'] = round(e_ * np.sin(p) + n_ * np.cos(p), 1); m['across'] = round(e_ * np.cos(p) - n_ * np.sin(p), 2); print('    ', {k: m[k] for k in ('ra', 'dec', 'sn', 'mag', 'width', 'ratio', 'along', 'across')})
import pickle
