"""The two VR exposures of 8 March 2015 (Data Lab cutout service, whole chip N10, calibrated) put into the layout of m1.py. Magnitudes are tied to Pan-STARRS r."""
import sys, os, json, numpy as np; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; import pred, prep_dl; prep = prep_dl.prep
from astropy.io import fits; from astropy.time import Time
W = os.environ['W']; vf = W+'view.json'; s, f = pred.fit('A5'); N = {}
for n, e in (('c4d_150308_025451', 419326), ('c4d_150308_025752', 419327)):
    k = f'decam-{e}-N10'; H = None
    for t, m in (('ooi', 'image'), ('ood', 'dq'), ('oow', 'iv')):
        x = [y for y in fits.open(W+f'vr_{n}_{t}_40.fits') if y.data is not None][0]; H = H or x.header
        fits.HDUList([fits.PrimaryHDU(header=H), fits.ImageHDU(np.maximum(x.data, 0) if m == 'iv' else x.data, H)]).writeto(W+f'img/{k}_{m}.fits', overwrite=True)
    mid = (Time(H['DATE-OBS'])+float(H['EXPTIME'])/172800).isot; ra, de, C = pred.at(s, f, [mid], ['W84']); w = np.sqrt(np.linalg.eigvalsh(C[0]))
    N[k] = dict(id=k, field='VR15', chip='N10', stn='W84', band='r', gain=float(H.get('GAINA') or 4.), scale=.262, persec=False, lay='datalab', sat=.6*float(H.get('SATURATE') or 40000), airmass=H.get('AIRMASS'), mid=mid, ra=float(ra[0]), dec=float(de[0]), target='A5', err=[float(w[1]), float(w[0])]); print(k, mid, H['FILTER'], H['EXPTIME'], H.get('GAINA'), H.get('SATURATE'), H.get('PROPID'), H.get('BUNIT'), N[k]['err'])
prep.cats('VR15', 109.10, 8.63); V = json.load(open(vf)); V.update(N); json.dump(V, open(vf, 'w'), indent=0)
