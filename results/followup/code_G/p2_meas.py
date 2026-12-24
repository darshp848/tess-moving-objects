"""Gaia-tied position of a source: p2_meas.py IMAGE RA DEC  (RA, Dec within 1 arcsec)."""
import sys, numpy as np, p2_lib as L
def meas(im, ra, de, rad=.04):
    v = [v for i, v in L.lst(ra, de).items() if L.same(i, im)]
    if not v: v = [v for i, v in L.pix.lst(ra, de).items() if L.same(i, im)]
    v = v[0]; t = L.midmjd(v[0], v[1]); J = L.Img(v[0], v[1], ra, de, 500); x, y = (np.array(J.w.all_world2pix(ra, de, 0)) - [J.x0, J.y0]).astype(float); f = J.fit(x, y); tie = L.tie(J, ra, de, L.epoch_year(t['mjd']), rad=rad); cd = np.cos(np.radians(de))
    ce = np.hypot(f['ex'], f['ey']) * L.PS / 1.414; return dict(im=im, ccd=v[1], band=v[2], mjd=t['mjd'], ra=f['ra'] + tie[0] / 3600 / cd, dec=f['dec'] + tie[1] / 3600, centroid_err=float(ce), tie=tie, sig=float(np.hypot(ce, tie[2] / np.sqrt(max(tie[3], 1)))), sn=f['sn'], flux=f['flux'], width_ratio=f['width_ratio'], fwhm=J.sig * 2.355 * L.PS, exptime=t['exptime'])
if __name__ == '__main__':
    r = meas(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])); print({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
