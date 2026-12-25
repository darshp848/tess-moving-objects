"""Unrelated sources that vanish on other nights: star-like, S/N 5 or more, brightness within 1 mag of the object, not seen within 1 arcsec in images of other nights. usage: W=... chance.py IMAGE MAG OTHER [OTHER ...]"""
import sys, os, json, numpy as np, pickle, sep, m1; from scipy.spatial import cKDTree
import __main__; __main__.PSF = m1.PSF
a, mag, oth = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
def cat(i, lim=None):
    f = m1.prepare(i); S = f['st']; f['t'] = t = m1.tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], *np.median(S[:, :2], 0)); D = f['data'].astype('f4').copy(order='C'); fw = f['fwhm']; g = np.mgrid[-4:5, -4:5]; K = np.exp(-(g**2).sum(0) / 2 / (fw / 2.35)**2).astype('f4')
    ob = sep.extract(D, 1.2, err=f['rms'].astype('f4').copy(order='C'), mask=f['mask'], minarea=3, filter_kernel=K, deblend_cont=.001); X, Y = m1.apply(t, ob['x'], ob['y']); ra, de = m1.untan(X, Y, f['r0'], f['d0']); return f, ob, ra, de
f, ob, ra, de = cat(a); z = m1.zeropoint(f, f['t'])['zp']; rad = max(1.5 * f['fwhm'], 4); l = f['lim']; cand = []
sd = m1.scatter(np.array([m1.forced(f, f['psf'], x, y, rad) for x, y in m1.blanks(f, 1000, 2000, 200, rmax=900)]))[0]; near = [cat(i) for i in oth]; T = [(cKDTree(np.c_[(r - ra.mean()) * np.cos(np.radians(de.mean())), d - de.mean()] * 3600), o[3], g_) for g_, o, r, d in [(n[0], n, n[2], n[3]) for n in near]]
P = np.c_[(ra - ra.mean()) * np.cos(np.radians(de.mean())), de - de.mean()] * 3600; cover = np.zeros(len(P), int); seen = np.zeros(len(P), bool)
for (tr, _, g), n in zip(T, near):
    X, Y = m1.tan(ra, de, g['r0'], g['d0']); x, y = m1.invert(g['t'], X, Y, *np.median(g['st'][:, :2], 0)); ll = g['lim']; on = (x > ll[0] + 8) & (x < ll[1] - 8) & (y > ll[2] + 8) & (y < ll[3] - 8); cover += on; seen |= on & (tr.query(P)[0] < 1.0)
S5 = z - 2.5 * np.log10(5 * sd); nob = 0
for i in np.where((cover >= min(2, len(oth))) & ~seen)[0]:
    q = m1.fitstar(f, f['psf'], ob['x'][i], ob['y'][i], rad, width=True)
    if q is None or q['flux'] < 5 * sd or not .7 < q['w'] < 1.4: continue
    m = z - 2.5 * np.log10(q['flux'])
    if abs(m - mag) > 1: continue
    x, y = int(q['x']), int(q['y'])
    if f['mask'][y-4:y+5, x-4:x+5].any(): continue
    cand.append((round(float(ra[i]), 5), round(float(de[i]), 5), round(float(q['flux'] / sd), 1), round(float(m), 2)))
A = (cover >= min(2, len(oth))).mean() * (l[1] - l[0]) * (l[3] - l[2]) * f['scale']**2
json.dump(dict(image=a, others=oth, mag=mag, limit5=float(S5), area_arcsec2=float(A), vanishing=cand, per_arcsec2=len(cand) / A), open(f"{m1.W}out/chance_{a}.json", 'w'), indent=0); print(a, 'limit', round(float(S5), 2), 'area %.0f sq arcsec' % A, 'detections', len(ob), 'vanishing', len(cand), 'per sq arcsec %.2e' % (len(cand) / A), cand[:12])
