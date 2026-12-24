"""Hunt and measure in the DECam chips that the assistant fetched from NOIRLab. python nochip.py ORBIT.json FILE [hunt|meas RA DEC]"""
import sys, json, glob, os, numpy as np, ls1, places, hunt, meas
from astropy.io import fits
from astropy.time import Time
D = os.path.dirname(os.path.abspath(__file__)) + '/../../results/archive/noirlab/'; F = {}; _c, _l = ls1.ccd, ls1.listing
def load(f):
    h = fits.open(D + f); p, e = h[0].header, h[1].header; a = h[1].data.astype(float); t = Time(p['DATE-OBS'].replace('+00:00', ''), scale='utc').mjd; sat = float(e.get('SATURATE') or p.get('SATURATE') or 6e4)
    q = (~np.isfinite(a)) | (a > .95 * sat); q[:12] = q[-12:] = True; q[:, :12] = q[:, -12:] = True; e['FWHM'] = float(e.get('FWHM') or 5); k = 'file:' + f; F[k] = (a, e, q.astype(int), (k, f[:17], p['FILTER'][0], float(p['EXPTIME']), 0, 0, t)); return k
def ccd(k, layer='ls-dr10', kind='image-data'): return ((F[k][0], F[k][1]) if kind == 'image-data' else (F[k][2], F[k][1])) if k in F else _c(k, layer, kind)
def listing(ra, de, layer): return [v[3] for v in F.values()] + list(_l(ra, de, layer))
ls1.ccd, ls1.listing = ccd, listing
if __name__ == '__main__':
    o = json.load(open(sys.argv[1])); k = load(sys.argv[2]); l = F[k][3]; jd = l[6] + 2400000.5 + l[3] / 172800; p = places.places(o, [(jd, 'W84')])[0]; print(l[1:4], 'mid', Time(jd, format='jd').iso, 'FWHM', F[k][1]['FWHM'], 'place', round(p['ra'], 5), round(p['dec'], 5))
    if sys.argv[3] == 'hunt':
        r = hunt.hunt(l[1], p, floor=1., layer='ls-dr10'); json.dump([{a: (b if not isinstance(b, (np.floating, np.integer)) else float(b)) for a, b in q.items()} for q in r['trans']], open(f'{ls1.SP}/n_{l[1]}.json', 'w'), default=float)
    else: m = meas.decam(k, float(sys.argv[4]), float(sys.argv[5]), jd, l[2]); m.update(jd=jd, file=sys.argv[2]); json.dump(m, open(f'{ls1.SP}/m_{l[1]}.json', 'w'))
