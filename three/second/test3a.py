"""Reviewer's own look at test 3a (A34, 31 August 2018, z, exposure 767360 chip N17).
Usage: python test3a.py SCRATCH RA DEC   (place from the reviewer's own orbit or from three/pred/A34.md)"""
import sys, glob, os, json, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import maximum_filter
S = sys.argv[1]; ra, dec = float(sys.argv[2]), float(sys.argv[3])
import measure2 as M
e = dict(kind='viewer', name='decam-767360-N17', chip='N17', band='z', ra=ra, dec=dec, probe_only=True, keep_map=True)
q = M.run(e); mp = q.pop('_map'); sn, rr, bad, sc = mp['sn'], mp['rr'], mp['bad'], mp['scale']
r05 = int(round(0.5 / sc)); 
here = float(sn[rr <= 0.5].max())
mx = maximum_filter(np.where(bad, -9, sn), footprint=np.hypot(*np.mgrid[-r05:r05 + 1, -r05:r05 + 1]) <= 0.5 / sc)
far = (rr > 3) & ~bad
print('utc_mid', q['utc_mid'], 'gaia', q['gaia_n'], q['gaia_scatter_arcsec'], 'fwhm', q['star_fwhm_arcsec'], 'limit', q['limit_3p5_mag'])
print('max S/N within 0.5 arcsec of the place: %.2f ; within 1.2: %.2f' % (here, q['max_sn_within_1p2arcsec']))
print('fraction of other places in the 53 arcsec box as high: %.4f (n pixels %d, about %d independent)' % ((mx[far] >= here).mean(), far.sum(), far.sum() / (np.pi * r05 ** 2)))
res = dict(place=[ra, dec], utc_mid=q['utc_mid'], sn_within_0p5=round(here, 2), sn_within_1p2=q['max_sn_within_1p2arcsec'], fraction_as_high_in_box=round(float((mx[far] >= here).mean()), 4), others=[])
t0 = fits.getheader(S + '/img/decam-767360-N17.image.fits')['MJD-OBS']
for f in sorted(glob.glob(S + '/img/*.image.fits') + glob.glob(S + '/sec/img/*.image.fits')):
    n = os.path.basename(f).replace('.image.fits', '')
    h = fits.open(f)
    if abs(h[0].header['MJD-OBS'] - t0) < 0.5: continue
    x, y = WCS(h[1].header).all_world2pix(ra, dec, 0, quiet=True)
    if not (np.isfinite(x) and 40 < x < 2000 and 40 < y < 4050): continue
    try: o = M.run(dict(kind='viewer', name=n, chip=n.split('-')[-1], band='?', ra=ra, dec=dec, probe_only=True, keep_map=True))
    except Exception as ex: print(n, 'failed', ex); continue
    mp = o['_map']; v = float(mp['sn'][mp['rr'] <= 0.5].max())
    print(n, o['utc_mid'][:16], 'S/N within 0.5: %.2f within 1.2: %.2f limit %.2f' % (v, o['max_sn_within_1p2arcsec'], o['limit_3p5_mag']))
    res['others'].append(dict(image=n, utc=o['utc_mid'][:16], sn_within_0p5=round(v, 2), sn_within_1p2=o['max_sn_within_1p2arcsec'], limit=o['limit_3p5_mag']))
json.dump(res, open(os.path.dirname(os.path.abspath(__file__)) + '/test3a.json', 'w'), indent=1)
