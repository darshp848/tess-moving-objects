"""Session F, T6: orbit F1 = TESS track + DECam 2015-03-08 (NSC DR2 mean place) + DECam 2019-11-14 (centroid in the DR11 CCD image).
No ZTF image is used. Prints elements and the places in the unused exposures.  f1.py [extra 'mjd,ra,dec,sig,tag' ...] -> W/fit_p1_F1.json (or F2 with extras)"""
import sys, json, pickle, numpy as np, cloud as c, t8, fit as F, fam3, pix3, fit_p1
W = t8.W
def centroid(ccd, ra, de, k=6):
    q = fam3.fmap(ccd); x, y = q['w'].all_world2pix(ra, de, 0); x, y = float(x), float(y)
    for _ in range(5):
        xi, yi = int(round(x)), int(round(y)); s = q['im'][yi - k:yi + k + 1, xi - k:xi + k + 1].astype('f8'); yy, xx = np.indices(s.shape); wgt = np.exp(-((yy - k - (y - yi))**2 + (xx - k - (x - xi))**2) / (2 * q['sig']**2)) * s; t = wgt.sum(); x, y = xi + (wgt * (xx - k)).sum() / t, yi + (wgt * (yy - k)).sum() / t
    a, d = q['w'].all_pix2world(x, y, 0); return float(a), float(d), q['meta']['mjd']
if __name__ == '__main__':
    a, d, m = centroid('decam-907568-N13', 118.42213, 4.10555); print('2019-11-14 centroid RA %.6f Dec %.6f  mjd mid %.5f' % (a, d, m))
    G = [(57089.12623, 110.816164, 7.642028, 0.25, 'DECam VR 2015-03-08 (NSC, 3 exposures)'), (m, a, d, 0.25, 'DECam z 2019-11-14 (DR11 pixels)')]; tag = 'F1'
    for s in sys.argv[1:]: v = s.split(','); G.append((float(v[0]), float(v[1]), float(v[2]), float(v[3]), v[4])); tag = 'F2'
    f, r = fit_p1.run('p1', G, tag, start_branch='F N- R-'); S, P, rows = pickle.load(open(W + 'fam_p1.pkl', 'rb')); ex = sorted({(q['exposure'][:17], q['mjd_mid']) for q in rows} | {('c4d_160303_024959', 57450.11658), ('c4d_160303_025255', 57450.11865)}, key=lambda z: z[1])
    E = {q['exposure']: q for q in json.load(open(W + 'epred_p1.json'))}; pr = fit_p1.predict(f, ex); json.dump(pr, open(W + f'pred_{tag}.json', 'w'))
    for q in pr:
        e = E.get(q['exposure']); cd = np.cos(np.radians(q['dec'])); print('  ', q['exposure'], round(q['mjd_mid'], 4), 'RA %.5f Dec %.5f  1-sigma %.2f x %.2f arcsec' % (q['ra'], q['dec'], *q['axes']), ('| E ZTF orbit minus this: dE %.2f dN %.2f arcsec' % ((e['ra'] - q['ra']) * cd * 3600, (e['dec'] - q['dec']) * 3600)) if e else '')
