"""test_image.py PEAK obs.json IMAGE : the rule on one unused image at the orbit fitted to obs.json."""
import sys, json, numpy as np, pix, follow_pair as F, link_ground as l
from known_place import get
from scipy.ndimage import maximum_filter
import archives as A
def test(k, obs, im, mjd, png=None, extra=.2):
    p0, ch, el, g, C, r = get(k, obs); P, S = F.places(k, g, p0, C, [mjd]); ra, de = P[0]; a0, d0 = ra[0], de[0]; c = np.cos(np.radians(d0)); V = np.cov(np.array([(ra - a0) * c, de - d0]) * 3600) + extra**2 * np.eye(2); iv = np.linalg.inv(V); w = np.sqrt(np.linalg.eigvalsh(V)); half = int(min(700, max(150, 3 * w[1] / .262 + 60)))
    L = pix.lst(a0, d0); t = A.decam_sec(im); me = [(i, v) for i, v in L.items() if A.decam_sec(i)[0] == t[0] and abs(A.decam_sec(i)[1] - t[1]) < 5]
    print('==', k, im, 'RA %.5f Dec %.5f axes %.1f x %.1f arcsec' % (a0, d0, w[1], w[0]), me)
    if not me: return None
    def m(v):
        s, x, y, wc, x0, y0, hd = pix.cut(v[0], v[1], a0, d0, half); sig = pix.seeing(pix.ccd(v[0], v[1])[0]); G, bad = pix.snmap(s, sig); yy, xx = np.indices(s.shape); R, D = wc.all_pix2world(xx + x0, yy + y0, 0); return G, bad, (R - a0) * c * 3600, (D - d0) * 3600, R, D, sig
    G, bad, X, Y, R, D, sig = m(me[0][1]); ot = []
    for i, v in L.items():
        if A.decam_sec(i)[0] == t[0]: continue
        try: q = m(v); ot.append((i, q))
        except Exception as e: pass
    pk = (G == maximum_filter(G, 7)) & (G >= 5) & ~bad; T = []
    for a, b in zip(*np.where(pk)):
        v = []
        for i, q in ot:
            iy = np.hypot(q[2] - X[a, b], q[3] - Y[a, b]) < .6
            if iy.any() and not q[1][iy].any(): v.append(q[0][iy].max())
        T.append((X[a, b], Y[a, b], G[a, b], max(v) if v else np.nan, len(v), R[a, b], D[a, b]))
    chi = lambda q, o=(0, 0): np.array([q[0] - o[0], q[1] - o[1]]) @ iv @ np.array([q[0] - o[0], q[1] - o[1]]); tr = [q for q in T if q[4] >= 2 and q[3] < 3.5]; rng = np.random.default_rng(1); n = cn = 0; h = half * .262 * .9
    while n < 50:
        o = rng.uniform(-h, h, 2)
        if chi(o) < 20: continue
        n += 1; cn += any(chi(q, o) < 5.99 for q in tr)
    print('  star sigma %.2f px, other nights %d, peaks S/N>=5 %d, absent on other nights %d, shifted places that pass %d/50' % (sig, len(ot), len(T), len(tr), cn))
    for q in sorted(T, key=chi)[:6]: print('    E %.2f N %.2f chi2 %.1f S/N %.1f other nights max %.1f of %d  RA %.6f Dec %.6f' % (q[0], q[1], chi(q), *q[2:]), 'PASS' if chi(q) < 5.99 and q[4] >= 2 and q[3] < 3.5 else '')
    b = [q for q in sorted(tr, key=chi) if chi(q) < 5.99]
    if b:
        from measure import measure
        for q in b: z = measure(*me[0][1][:2], q[5], q[6]); print('    fit', {a: (round(z[a], 6) if isinstance(z[a], float) else z[a]) for a in ('ra', 'dec', 'err_arcsec', 'sn', 'fwhm', 'star_fwhm', 'flux')})
        if png: pix.look(b[0][5], b[0][6], im, png)
    return b
if __name__ == '__main__':
    T = {r['im']: r for r in json.load(open('/root/work/fu13/more_%s.json' % sys.argv[1]))}
    for im in sys.argv[3:]: test(sys.argv[1], json.load(open(sys.argv[2])), im, T[im]['mjd'], f'/root/work/fu13/{sys.argv[1]}_{im}.png')
