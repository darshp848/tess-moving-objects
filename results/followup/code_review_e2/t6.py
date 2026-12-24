import json, numpy as np, dec
from scipy.ndimage import maximum_filter
q = json.load(open('/root/work/rev2/t6.json'))['c4d_200201_083517']; im = dec.Im(q['layer'], q['ccd']); x, y = im.xy(q['ra'], q['dec']); print('exptime', im.exp, 'band', im.band, 'zp', im.zp, 'mjd %.5f (assumed %.5f)' % (im.mjd, q['mjd']), 'pixel', round(x), round(y), im.a.shape, flush=True)
im.tie(min(max(x, 750), im.a.shape[1] - 750), min(max(y, 750), im.a.shape[0] - 750)); off = getattr(im, 'off', (0, 0)); c = np.cos(np.radians(q['dec'])); M, x0, y0, bad, b, sd = im.sn(x, y, half=260)
print('tie', np.round(off, 3), 'star sigma %.2f px' % im.sig, 'depth5 %.2f' % (im.zp - 2.5 * np.log10(5 * sd * 4 * np.pi * im.sig**2)), flush=True)
V = np.array(q['cov']); w, U = np.linalg.eigh(V); A = np.sqrt(w[1]) * 2.45 + .5; B = np.sqrt(w[0]) * 2.45 + .5; umaj, umin = U[:, 1], U[:, 0]
pk = np.argwhere((M == maximum_filter(M, 5)) & (M >= 4.0)); ra, de = im.w.all_pix2world(pk[:, 1] + x0, pk[:, 0] + y0, 0); dE = (ra - q['ra']) * c * 3600 - off[0]; dN = (de - q['dec']) * 3600 - off[1]; s = M[pk[:, 0], pk[:, 1]]
def inside(cE, cN): u = (dE - cE) * umaj[0] + (dN - cN) * umaj[1]; v = (dE - cE) * umin[0] + (dN - cN) * umin[1]; return (u / A)**2 + (v / B)**2 <= 1
k = inside(0, 0); print('ellipse half axes %.1f x %.1f arcsec; share masked in the box %.2f' % (A, B, bad.mean()))
for i in np.flatnonzero(k):
    m = im.measure(q['ra'] + dE[i] / 3600 / c, q['dec'] + dN[i] / 3600, 0.6); u = dE[i] * umaj[0] + dN[i] * umaj[1]; v = dE[i] * umin[0] + dN[i] * umin[1]
    print('IN ELLIPSE: S/N %.1f at E %.2f N %.2f arcsec of the place (along %.2f, across %.2f arcsec); centroid RA %.5f Dec %.5f width %.2f mag %s' % (s[i], dE[i], dN[i], u, v, m.get('ra', np.nan), m.get('dec', np.nan), m.get('width_ratio', np.nan), m.get('mag')), flush=True)
    if s[i] >= 5: o, nl = dec.others(m['ra'], m['dec'], '200201', maxn=4, rad=1.0); print('   other nights:', o)
rng = np.random.default_rng(1); n5 = []; n4 = []
for _ in range(50):
    r_ = rng.uniform(8, 40); t = rng.uniform(0, 2 * np.pi); kk = inside(r_ * np.cos(t), r_ * np.sin(t)); n5.append(int((s[kk] >= 5).sum())); n4.append(int((s[kk] >= 4).sum()))
print('50 shifted ellipses: with a source >= 5:', sum(n > 0 for n in n5), '; >= 4:', sum(n > 0 for n in n4)); print('mjd for the fit %.5f' % im.mjd)
