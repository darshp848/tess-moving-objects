"""Reviewer: asteroid 363977 in the CFHT images (time check), forced light at predicted places, source densities.
Usage: python rcheck.py SCRATCH REPO"""
import sys, json, numpy as np, sep, warnings
sys.argv = sys.argv[:3] + ['/dev/null']; warnings.simplefilter('ignore')
import importlib.util
src = open(__file__.replace('rcheck', 'rmeas')).read().split('jobs = []')[0]; exec(src)
out = {}
# 1. asteroid 363977 (JPL Horizons, site 568, astrometric ICRF) at the middle of R and B
for name, ra, de in (('cfht-602494', 329.386413201, -7.573798191), ('cfht-602495', 329.385902623, -7.574027979)):
    m = measure(name, ra, de, 3, 1500); out['363977 ' + name] = [dict(dE=s['dE'], dN=s['dN'], sn=s['sn'], mag=float(s['mag_G_scale']), err=s['err'][0], axis=s['axis']) for s in m['sources_within_10arcsec'][:4]]; print(name, out['363977 ' + name])
# 2. densities: all sources as bright as the claimed one, whole chip
from astropy.io import fits
for name, lo in (('cfht-602494', 10), ('sdss-2576-5-52-r', 5), ('sdss-1659-2-158-r', 5), ('sdss-2576-5-52-i', 5), ('sdss-2576-5-52-g', 5), ('sdss-1659-2-158-i', 5), ('sdss-1659-2-158-g', 5)):
    im = np.ascontiguousarray(fits.open(f'{S}/old/{name}.fits')[0].data.astype(float)); bk = sep.Background(im, bw=64, bh=64); d = im - bk.back(); rms = bk.rms()
    ob = sep.extract(d, 1.5, err=rms, minarea=4); fw = 4.15 if 'cfht' in name else 3.6; fl, fe, _ = sep.sum_circle(d, ob['x'], ob['y'], 0.68 * fw, err=rms); sn = fl / fe
    sc = 0.2055 if 'cfht' in name else 0.396; area = im.size * sc * sc
    out['density ' + name] = dict(n_sn_over=int((sn >= lo).sum()), threshold=lo, per_arcsec2=float((sn >= lo).sum() / area), n_within_1mag_of_sn=None); print(name, out['density ' + name])
json.dump(out, open(S + '/review/rcheck.json', 'w'), indent=1)
