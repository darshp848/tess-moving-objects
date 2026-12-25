"""First program on CFHT 12K chips and SDSS frames: every source in the region of the prediction, other nights from DECam, moved regions (three_test.py), then the final place (final3.py).
job3.py PRED.json OUT.json NAME ..."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie, final3, three_test, dec16, job2; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
S = os.environ['S']; OFF = dict(R=-.35, B=.9)            # R and B from Gaia G for ordinary stars, rough
def load(n):
    x = fits.open(f'{S}/old/{n}.fits')[0]; h = x.header
    if n[0] == 'c':
        d = x.data * 1.6; bad = (x.data <= 0) | (x.data > 60000); ds = dec16.sec(h['DATASEC']); m = np.ones(d.shape, bool); m[ds] = False; bad |= m; d[bad] = np.median(d[~bad]); ex = float(h['EXPTIME']); mid = Time(h['DATE-OBS'] + 'T' + h['UTC-OBS']).mjd + ex / 172800; a = (WCS(h), ex, mid, 25., .206, 1.); b = str(h['FILTER'])[0]; C = tie.make(n, d, bad, *a, 1, 60); c = dec16.hot(d, bad, C.sig); C = tie.make(n, d, bad | c, *a, 1, 60, None, int(os.environ.get('DEG', '3'))); C.zp = dec16.zero_g(C, OFF[b])[0]; C.nhot = int(c.sum())
    else:
        b = n[-1]; ex = 53.9; y = {'2576': 254, '1659': 81}[n.split('-')[1]]; mid = Time(h['DATE-OBS'] + 'T' + h['TAIHMS'], scale='tai').utc.mjd + (y * .02633 - 26.95) / 86400; k = 1 / float(h['NMGY']); d = x.data * k; zp = 22.5 + 2.5 * np.log10(k) - 2.5 * np.log10(ex); C = tie.make(n, d, ~np.isfinite(d), WCS(h), ex, mid, zp, .396, 4.8, 1, 40); C.zp = zp - .1
    return C, b
if __name__ == '__main__':
    P = json.load(open(sys.argv[1])); f = os.path.dirname(os.path.abspath(__file__)) + '/../' + sys.argv[2]; out = json.load(open(f)) if os.path.exists(f) else {}
    for n in sys.argv[3:]:
        q = P[n]
        try:
            C, b = load(n); print(n, 'mid', Time(C.mjd, format='mjd').isot, 'fwhm %.2f' % C.fwhm, 'lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 'gaia', C.nt, C.s.round(3), 'shift px', C.pre, 'expected', round(q['mag'], 1), flush=True)
            L = [z for z in imgs.listing(q['ra'], q['dec']) if z[1] in 'gri']; w = {'B': 'g', 'R': 'r'}.get(b, b); L.sort(key=lambda z: -z[3] * (3 if z[1] == w else 1) * dict(g=1.3, r=1.5, i=1.2)[z[1]]); R = []; nights = set()
            for z in L:
                if int(z[2]) in nights: continue
                D = imgs.Chip(z[0]); D.zp = imgs.zeropoint(D, z[1])
                try: tie.prepare(D, None, 60)
                except Exception as x: print('  other night not tied', z[0], repr(x)[:60]); continue
                if D.at(q['ra'], q['dec'], 1.) is None and q['hl'] < 5: continue
                R.append(D); nights.add(int(z[2])); print('  other night', z, 'lim5 %.2f' % (D.zp - 2.5 * np.log10(5 * D.sd / D.flux1 / D.exp)), flush=True)
                if len(R) == 3: break
            r = three_test.test(C, q, q['hl'], q['hw'], q['mag'], R, b, n=1000); src = r.pop('sources'); print('  ', json.dumps(r)); [print('    source', json.dumps(z)) for z in src]; g = [z for z in src if z['ok']]; out[n] = dict(test=r, sources=src, fwhm=round(C.fwhm, 2), n_gaia=C.nt, other_nights=[D.name for D in R], passing=len(g))
            if len(g) == 1:
                z = final3.final(C, g[0]['ra'], g[0]['dec'], b, .5); X = C.pix(z['ra'], z['dec'])[0]; c = np.cos(np.radians(q['dec'])); ny, nx = C.a.shape; z.update(dE=round((z['ra'] - q['ra']) * c * 3600, 3), dN=round((z['dec'] - q['dec']) * 3600, 3), limits=r['shape_limits'], other=[dict(image=D.name, sn=(lambda v: None if v is None else round(v, 1))(D.at(z['ra'], z['dec'], 1.)), neighbour_within_2arcsec=job2.nearpeak(D, z['ra'], z['dec'])) for D in R], bad_near=job2.near_bad(C, *X), edge=round(float(min(X[0], nx - X[0], X[1], ny - X[1]))))
                deep = [o for o in z['other'] if o['sn'] is not None]; z['blend'] = any(o['neighbour_within_2arcsec'] >= 5 for o in deep if o['neighbour_within_2arcsec'] is not None); z['accepted'] = bool(z['sn'] >= 5 and len(deep) >= 2 and not z['blend'] and not z['bad_near'] and z['n_gaia'] >= 15 and z['edge'] >= 10); out[n].update(z); print('  FINAL', json.dumps(z), flush=True)
        except Exception as x: import traceback; out[n] = dict(error=repr(x)[:200]); traceback.print_exc()
        json.dump(out, open(f, 'w'), indent=1, default=float)
