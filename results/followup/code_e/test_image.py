"""test_image.py PEAK obs.json IMAGE : the rule on one unused image at the orbit fitted to obs.json."""
import sys, json, numpy as np, pix, follow_pair as F, link_ground as l
from known_place import get
from scipy.ndimage import maximum_filter
import archives as A
def pix_width(v, ra, de, sig):
    a, w, _ = pix.ccd(v[0], v[1]); x, y = map(float, w.all_world2pix(ra, de, 0)); xi, yi = int(round(x)), int(round(y)); q = np.array(a[yi - 6:yi + 7, xi - 6:xi + 7], float)
    try: return pix.gsig(q - np.median(q)) / sig
    except Exception: return 0.
def place(k, obs, mjd):
    if obs: import nbody; P = nbody.where(nbody.nfit(k, obs), [mjd])[0]; return *P[0], P[0][0][0], P[0][1][0]
    import pickle, cloud as c
    P = c.places(pickle.load(open(l.D + k + '.pkl', 'rb'))[0], [mjd + 2400000.5 + 69.184 / 86400], l.site)[0]; return *P, np.median(P[0]), np.median(P[1])
def test(k, obs, im, mjd, png=None, extra=None):
    ra, de, a0, d0 = place(k, obs, mjd); extra = extra or (.2 if obs else 2.); c = np.cos(np.radians(d0)); V = np.cov(np.array([(ra - a0) * c, de - d0]) * 3600) + extra**2 * np.eye(2); iv = np.linalg.inv(V); w = np.sqrt(np.linalg.eigvalsh(V)); half = int(min(700, max(150, 3 * w[1] / .262 + 60)))
    L = pix.lst(a0, d0); t = A.decam_sec(im); me = [(i, v) for i, v in L.items() if A.decam_sec(i)[0] == t[0] and abs(A.decam_sec(i)[1] - t[1]) < 5]
    print('==', k, im, 'RA %.5f Dec %.5f axes %.1f x %.1f arcsec' % (a0, d0, w[1], w[0]), me)
    if not me: return None
    v0 = me[0][1]; s, x, y, wc, x0, y0, hd = pix.cut(v0[0], v0[1], a0, d0, half); ARR, WC, _ = pix.ccd(v0[0], v0[1]); qx, qy = WC.all_world2pix(ra, de, 0); on = (qx > 5) & (qx < ARR.shape[1] - 6) & (qy > 5) & (qy < ARR.shape[0] - 6); print('  share of the cloud on this CCD %.2f' % on.mean(), 'median place at x %.0f y %.0f of %s' % (np.median(qx), np.median(qy), ARR.shape[::-1])); sig = pix.seeing(pix.ccd(v0[0], v0[1])[0]); G, bad = pix.snmap(s, sig); pk = (G == maximum_filter(G, 7)) & (G >= 5) & ~bad; py, px = np.where(pk); R, D = wc.all_pix2world(px + x0, py + y0, 0); T = [[(r - a0) * c * 3600, (d - d0) * 3600, float(G[u, v]), [], r, d] for r, d, u, v in zip(R, D, py, px)]; no = 0
    for i, v in L.items():
        if A.decam_sec(i)[0] == t[0]: continue
        try: s2, _, _, w2, X0, Y0, _ = pix.cut(v[0], v[1], a0, d0, half)
        except Exception: continue
        g2, b2 = pix.snmap(s2.astype('f4'), 1.7); no += 1; qx, qy = w2.all_world2pix(R, D, 0); qx -= X0; qy -= Y0
        for q, u, z in zip(T, qx, qy):
            if not (4 < u < s2.shape[1] - 5 and 4 < z < s2.shape[0] - 5): continue
            iu, iz = int(round(u)), int(round(z)); yy, xx = np.mgrid[iz - 3:iz + 4, iu - 3:iu + 4]; m = np.hypot(xx - u, yy - z) < 2.3
            if not b2[iz - 3:iz + 4, iu - 3:iu + 4][m].any(): q[3].append(float(g2[iz - 3:iz + 4, iu - 3:iu + 4][m].max()))
    T = [(q[0], q[1], q[2], max(q[3]) if q[3] else np.nan, len(q[3]), q[4], q[5]) for q in T]
    chi = lambda q, o=(0, 0): np.array([q[0] - o[0], q[1] - o[1]]) @ iv @ np.array([q[0] - o[0], q[1] - o[1]]); tr0 = [q for q in T if q[4] >= 2 and q[3] < 3.5]; W = [pix_width(me[0][1], q[5], q[6], sig) for q in tr0]; print('  absent on other nights %d, star-like %d' % (len(tr0), sum(.7 < z < 1.3 for z in W))); tr = [q for q, z in zip(tr0, W) if .7 < z < 1.3]; rng = np.random.default_rng(1); n = cn = 0; h = half * .262 * .9; A95 = np.pi * 5.99 * w[0] * w[1]; print('  chance sources of this kind expected in the ellipse %.2f' % (len(tr) * A95 / (2 * half * .262)**2))
    for _ in range(3000):
        if n == 50: break
        o = rng.uniform(-h, h, 2)
        if chi(o) < 20: continue
        n += 1; cn += any(chi(q, o) < 5.99 for q in tr)
    print('  star sigma %.2f px, other-night images %d, peaks S/N>=5 %d, absent on other nights %d, shifted places that pass %d/%d' % (sig, no, len(T), len(tr), cn, n))
    for q in [q for q in sorted(T, key=chi) if chi(q) < 5.99 and not q[3] > 6][:9]: print('    E %.2f N %.2f chi2 %.1f S/N %.1f other nights max %.1f of %d  RA %.6f Dec %.6f' % (q[0], q[1], chi(q), *q[2:]), 'PASS' if q in tr else '')
    b = [q for q in sorted(tr, key=chi) if chi(q) < 5.99]
    if b:
        from measure import measure
        for q in b: z = measure(*me[0][1][:2], q[5], q[6]); print('    fit', {a: (round(z[a], 6) if isinstance(z[a], float) else z[a]) for a in ('ra', 'dec', 'err_arcsec', 'sn', 'fwhm', 'star_fwhm', 'flux')})
        if png: pix.look(b[0][5], b[0][6], im, png)
    return b
if __name__ == '__main__':
    if sys.argv[2] == '-': T = {f[1]: dict(mjd=float(f[2])) for f in (q.split() for q in open('/root/work/fu13/pred.txt')) if f[0] == sys.argv[1]}
    else: T = {r['im']: r for r in json.load(open('/root/work/fu13/more_%s.json' % sys.argv[1]))}
    for im in sys.argv[3:]: test(sys.argv[1], [] if sys.argv[2] == '-' else json.load(open(sys.argv[2])), im, T[im]['mjd'], f'/root/work/fu13/{sys.argv[1]}_{im}.png')
