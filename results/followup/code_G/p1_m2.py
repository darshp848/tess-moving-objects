"""Session G: p1, second pass. Finds the S/N peak within 2 arcsec of an approximate place, then fits it. Prints header times."""
import sys, json, numpy as np
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b')
import pix
from measure import measure
pix.D = '/root/work/g_p1/img/'
def near(y, c, ra, de, rad=2.0):
    s, x, yy, w, x0, y0, hd = pix.cut(y, c, ra, de, 60); G, bad = pix.snmap(s, pix.seeing(pix.ccd(y, c)[0])); iy, ix = np.indices(s.shape); d = np.hypot(ix - x, iy - yy) * .262; G = np.where(d < rad, G, -9); j = np.unravel_index(G.argmax(), G.shape)
    R, D = w.all_pix2world(j[1] + x0, j[0] + y0, 0); return float(R), float(D), float(G[j]), hd
if __name__ == '__main__':
    for l in sys.argv[1:]:
        y, c, ra, de = l.split(','); ra, de = float(ra), float(de); R, D, sn, hd = near(y, c, ra, de); z = measure(y, c, R, D); z.pop('zp')
        print(c, 'map peak S/N %.1f' % sn, 'fit RA %.6f Dec %.6f err %.2f S/N %.1f fwhm %.2f stars %.2f' % (z['ra'], z['dec'], z['err_arcsec'], z['sn'], z['fwhm'], z['star_fwhm']), 'from start %.2f %.2f' % ((z['ra'] - ra) * np.cos(np.radians(de)) * 3600, (z['dec'] - de) * 3600))
        print('    ', {k: hd[k] for k in hd if k in ('DATE-OBS', 'MJD-OBS', 'EXPTIME', 'TIME-OBS', 'FILTER', 'MAGZERO', 'MAGZPT', 'CCDZPT', 'SEEING', 'FWHM', 'EXPNUM', 'CCDNAME', 'PLVER')})
