"""Magnitude of a source and 5 sigma depth of the image there, zero point from NSC DR2 stars (mean magnitudes) fitted the same way.
p2_mag.py IMAGE RA DEC [IMAGE RA DEC ...]"""
import sys, os, json, pickle, numpy as np, p2_lib as L
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_e')
from nsc import q
def stars(ra, de, rad=.035):
    f = L.W + 'nsc_%.4f_%.4f.pkl' % (ra, de)
    if not os.path.exists(f): pickle.dump(q(f"SELECT ra,dec,gmag,rmag,imag,zmag,ndetg,ndetr,ndeti,ndetz,class_star FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},{rad}) AND class_star>0.8", tries=4), open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
def mag(im, ra, de):
    v = [v for i, v in L.lst(ra, de).items() if L.same(i, im)][0]; b = v[2]; J = L.Img(v[0], v[1], ra, de, 500); x, y = (np.array(J.w.all_world2pix(ra, de, 0)) - [J.x0, J.y0]).astype(float); f = J.fit(x, y); Z = []
    for s in stars(ra, de):
        try: m = float(s[b + 'mag']); n = int(s['ndet' + b])
        except (ValueError, KeyError): continue
        if not (16.5 < m < 20.5 and n >= 2): continue
        xs, ys = (np.array(J.w.all_world2pix(float(s['ra']), float(s['dec']), 0)) - [J.x0, J.y0]).astype(float)
        if not (12 < xs < J.s.shape[1] - 12 and 12 < ys < J.s.shape[0] - 12): continue
        r = J.fit(xs, ys)
        if r is None or r['sn'] < 15 or not .8 < r['width_ratio'] < 1.25 or np.hypot(r['x'] - xs, r['y'] - ys) > 2: continue
        Z.append(m + 2.5 * np.log10(r['flux']))
    if len(Z) < 4: return dict(im=im, band=b, stars=len(Z))
    zp = float(np.median(Z)); sc = float(1.4826 * np.median(abs(np.array(Z) - zp))); d5 = zp - 2.5 * np.log10(5 * J.nsm * 4 * np.pi * J.sig**2)
    return dict(im=im, band=b, zp=round(zp, 3), zp_scatter=round(sc, 3), stars=len(Z), mag=round(float(zp - 2.5 * np.log10(f['flux'])), 2), mag_err=round(float(1.0857 / f['sn']), 2), sn=round(float(f['sn']), 1), depth5=round(float(d5), 2), fwhm=round(J.sig * 2.355 * L.PS, 2))
if __name__ == '__main__':
    a = sys.argv[1:]
    for k in range(0, len(a), 3):
        try: print(mag(a[k], float(a[k + 1]), float(a[k + 2])), flush=True)
        except Exception as e: print(a[k], 'ERROR', repr(e)[:150], flush=True)
