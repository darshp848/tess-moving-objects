"""p4 in CFHT MegaCam gri images of 2017-03-30 (CADC cutouts): astrometry on Gaia stars, sources near the predicted place."""
import sys, io, os, json, csv, numpy as np, requests, time, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/root/work/fu13'); import p4w, nbody
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, maximum_filter
D = '/root/work/fu13/cfht/'; os.makedirs(D, exist_ok=True); I = {'2089318': 57842.5249, '2089319': 57842.5259, '2089320': 57842.5269, '2089323': 57842.5387}
f = p4w.orb('p4now'); P, _ = nbody.where(f, list(I.values()), 400, nbody.code('T14')); G = D + 'gaia.csv'
if not os.path.exists(G):
    r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY='SELECT ra,dec,phot_g_mean_mag,pmra,pmdec FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(215.691,-25.4117,0.08))'), timeout=60); open(G, 'w').write(r.text)
g = [(float(x['ra']) + float(x['pmra'] or 0) * 1.25 / 3.6e6 / .903, float(x['dec']) + float(x['pmdec'] or 0) * 1.25 / 3.6e6, float(x['phot_g_mean_mag'] or 99)) for x in csv.DictReader(open(G))]; g = np.array(g)
for (i, mj), (ra, de) in zip(I.items(), P):
    fn = D + i + '.fits'
    if not os.path.exists(fn):
        for t in range(3):
            r = requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', params=dict(ID=f'cadc:CFHT/{i}p.fits.fz', CIRCLE=f'{ra[0]:.5f} {de[0]:.5f} 0.045'), timeout=(10, 100))
            if r.ok: open(fn, 'wb').write(r.content); break
            print(i, r.status_code, r.text[:100]); time.sleep(3)
        else: continue
    for h in fits.open(fn):
        if h.data is None or h.data.ndim != 2: continue
        w = WCS(h.header); a = h.data.astype('f4'); x, y = w.all_world2pix(ra[0], de[0], 0)
        if not (8 < x < a.shape[1] - 8 and 8 < y < a.shape[0] - 8): continue
        a = a - np.median(a); sg = 1.6; s = gaussian_filter(a, sg); sd = 1.48 * np.median(abs(s - np.median(s))); s /= sd; pk = np.argwhere((s == maximum_filter(s, 7)) & (s > 4.5)); X = pk[:, ::-1].astype(float)
        for q in range(len(X)):
            yy, xx = pk[q]
            if 4 < xx < a.shape[1] - 5 and 4 < yy < a.shape[0] - 5: b = s[yy - 1:yy + 2, xx - 1:xx + 2]; X[q] += [(b[1, 2] - b[1, 0]) / 2 / max(2 * b[1, 1] - b[1, 0] - b[1, 2], 1e-3), (b[2, 1] - b[0, 1]) / 2 / max(2 * b[1, 1] - b[2, 1] - b[0, 1], 1e-3)]
        r, d = w.all_pix2world(X[:, 0], X[:, 1], 0); cd = np.cos(np.radians(de[0])); R = np.c_[(r[:, None] - g[:, 0]) * cd * 3600, ]; Dd = (d[:, None] - g[:, 1]) * 3600; m = (np.hypot(R, Dd) < 2) & (g[:, 2] > 16) & (g[:, 2] < 20.8); of = np.array([np.median(R[m]), np.median(Dd[m])]); sc = 1.48 * np.median(np.hypot(R[m] - of[0], Dd[m] - of[1])); v = s[pk[:, 0], pk[:, 1]]; zi, gi = np.where(m); zp = np.median(g[gi, 2] + 2.5 * np.log10(v[zi])); V = np.cov(np.array([(ra - ra[0]) * cd, de - de[0]]) * 3600) + .04 * np.eye(2); iv = np.linalg.inv(V)
        print(i, h.header.get('EXTNAME'), a.shape, 'place x %.0f y %.0f, Gaia stars %d, offset %.2f %.2f scatter %.2f, 5 sigma depth (Gaia G scale) %.1f' % (x, y, m.any(0).sum(), *of, sc, zp - 2.5 * np.log10(5)))
        e = (r - ra[0]) * cd * 3600 - of[0]; n = (d - de[0]) * 3600 - of[1]; c = np.einsum('ni,ij,nj->n', np.c_[e, n], iv, np.c_[e, n]); gm = np.hypot(R - of[0], Dd - of[1]).min(1)
        for z in np.flatnonzero((c < 9.2) | (np.hypot(e, n) < 6)): print('     E %.2f N %.2f chi2 %.1f S/N %.1f mag %.1f Gaia at %.1f" RA %.6f Dec %.6f' % (e[z], n[z], c[z], v[z], zp - 2.5 * np.log10(v[z]), gm[z], ra[0] + e[z] / 3600 / cd, de[0] + n[z] / 3600))
