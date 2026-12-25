"""Reviewer: where does the 10-position orbit of A34 put it in exposure 947769 (23 October 2020, i, 80 s),
and what is there? Usage: python test_oct2020.py DE440S.bsp SCRATCH"""
import sys, json, os, numpy as np
bsp, S = sys.argv[1], sys.argv[2]; sys.argv = [sys.argv[0], S]
import measure2 as M
sys.argv = [sys.argv[0], bsp]
import orbit2 as O
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(HERE + '/../positions.json')); OB = json.load(open(HERE + '/../orbits.json'))['objects']
pos = P['A34']['positions']; f = O.fit(pos, np.array(OB['A34']['barycentric_state_icrf']), OB['A34']['epoch_jd_tdb'])
out = {}
for chip in ('S29', 'S30'):
    fn = S + '/img/decam-947769-%s.image.fits' % chip; h = fits.open(fn); p = h[0].header
    t = Time(p['MJD-OBS'], format='mjd', scale='utc') + p['EXPTIME'] / 2 / 86400.
    q = [dict(utc_mid=t.isot, stn='W84')]; jd, obs = O.prep(q); pr, dist = O.predict(f['state'], f['jd0'], jd, obs)
    J = np.zeros((2, 6))
    for k in range(6):
        hh = 1e-6 if k < 3 else 1e-9; s = f['state'].copy(); s[k] += hh; p1, _ = O.predict(s, f['jd0'], jd, obs)
        J[0, k] = (p1[0, 0] - pr[0, 0]) * np.cos(np.radians(pr[0, 1])) * 3600 / hh; J[1, k] = (p1[0, 1] - pr[0, 1]) * 3600 / hh
    w = np.linalg.eigvalsh(J @ f['cov'] @ J.T)
    x, y = WCS(h[1].header).all_world2pix(pr[0, 0], pr[0, 1], 0)
    ny, nx = h[1].data.shape
    row = dict(utc_mid=t.isot, exptime=p['EXPTIME'], band=p.get('FILTER', '')[:1], predicted=[round(float(pr[0, 0]), 6), round(float(pr[0, 1]), 6)], sigma_long_short=[round(float(np.sqrt(w[1])), 2), round(float(np.sqrt(w[0])), 2)],
               pixel=[round(float(x), 1), round(float(y), 1)], chip_size=[nx, ny], on_chip=bool(0 < x < nx and 0 < y < ny), dist_au=round(float(dist[0]), 3))
    print(chip, row, flush=True)
    if 60 < x < nx - 60 and 60 < y < ny - 60:
        e = dict(kind='viewer', name='decam-947769-%s' % chip, chip=chip, band='i', ra=float(pr[0, 0]), dec=float(pr[0, 1]))
        m = M.run(e); row['measured'] = {k: m.get(k) for k in ('star_fwhm_arcsec', 'limit_3p5_mag', 'max_sn_within_4arcsec', 'max_sn_within_1p2arcsec', 'bad_pixel_fraction_within_4arcsec', 'sources', 'gaia_n')}
        print(json.dumps(row['measured'])[:1500])
    out[chip] = row
json.dump(out, open(HERE + '/test_oct2020.json', 'w'), indent=1)
