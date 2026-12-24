"""Position, flux and width of a source from viewer pixels (image rounded place). measure(y, ccd, ra, dec)."""
import sys, numpy as np, pix
from scipy.optimize import least_squares
def measure(y, c, ra, de, n=7):
    a, w, hd = pix.ccd(y, c); x, z = map(float, w.all_world2pix(ra, de, 0)); xi, yi = int(round(x)), int(round(z)); b = np.array(a[yi - n:yi + n + 1, xi - n:xi + n + 1], float); q = np.array(a[max(0, yi - 100):yi + 100, max(0, xi - 100):xi + 100], float); no = 1.48 * np.median(abs(q - np.median(q))); yy, xx = np.indices(b.shape) - n
    f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / p[3]**2) + p[4] + p[5] * xx + p[6] * yy + p[7] * xx * yy + p[8] * xx**2 + p[9] * yy**2 - b) / no).ravel()
    r = least_squares(f, [b[n - 1:n + 2, n - 1:n + 2].max() - np.median(b), x - xi, z - yi, 1.8, np.median(b), 0, 0, 0, 0, 0]); C = np.linalg.inv(r.jac.T @ r.jac); p = r.x; R, D = w.all_pix2world(p[1] + xi, p[2] + yi, 0); s = pix.seeing(a)
    return dict(ra=float(R), dec=float(D), err_arcsec=float(np.sqrt(C[1, 1] + C[2, 2]) * .262 / 1.414), sn=float(p[0] / np.sqrt(C[0, 0])), fwhm=float(abs(p[3]) * 2.355 * .262), star_fwhm=s * 2.355 * .262, flux=float(2 * np.pi * p[0] * p[3]**2), chi=float(2 * r.cost / b.size), off=(float((R - ra) * np.cos(np.radians(de)) * 3600), float((D - de) * 3600)), zp={k: hd[k] for k in hd if 'ZP' in k or 'ZEROP' in k or k in ('EXPTIME', 'DATE-OBS', 'MJD-OBS')})
if __name__ == '__main__': print(measure(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])))
