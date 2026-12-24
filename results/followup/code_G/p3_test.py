"""The rule on one image at a written prediction. p3_test.py pred.json IMAGE [IMAGE...]
pred.json: {image: {ra, dec, cov (arcsec^2, E N)}}. Lists every peak S/N >= 5 near the place with its chi2 and its value on other nights."""
import p3_env, pix, sys, json, numpy as np
from scipy.ndimage import maximum_filter
A = pix.A
def maps(v, a0, d0, half):
    s, x, y, wc, x0, y0, hd = pix.cut(v[0], v[1], a0, d0, half); sig = pix.seeing(pix.ccd(v[0], v[1])[0]); G, bad = pix.snmap(s, sig); yy, xx = np.indices(s.shape); R, D = wc.all_pix2world(xx + x0, yy + y0, 0); c = np.cos(np.radians(d0))
    return G, bad, (R - a0) * c * 3600, (D - d0) * 3600, R, D, sig, s
def test(pr, im, png=None):
    a0, d0 = pr['ra'], pr['dec']; V = np.array(pr['cov']); iv = np.linalg.inv(V); w = np.sqrt(np.linalg.eigvalsh(V)); half = int(min(700, max(150, 3 * w[1] / .262 + 60)))
    L = pix.lst(a0, d0); t = A.decam_sec(im); me = [(i, v) for i, v in L.items() if A.decam_sec(i)[0] == t[0] and abs(A.decam_sec(i)[1] - t[1]) < 5]
    print('==', im, 'RA %.5f Dec %.5f axes %.1f x %.1f arcsec' % (a0, d0, w[1], w[0]), me, 'listed exposures', len(L), flush=True)
    if not me: return None
    G, bad, X, Y, R, D, sig, raw = maps(me[0][1], a0, d0, half); ot = []
    for i, v in L.items():
        if A.decam_sec(i)[0] == t[0]: continue
        try: ot.append((i, maps(v, a0, d0, half)))
        except Exception as e: print('   other night', i, 'error', str(e)[:60])
    pk = (G == maximum_filter(G, 7)) & (G >= 5) & ~bad; T = []
    for a, b in zip(*np.where(pk)):
        v = []
        for i, q in ot:
            iy = np.hypot(q[2] - X[a, b], q[3] - Y[a, b]) < .6
            if iy.any() and not q[1][iy].any(): v.append(q[0][iy].max())
        T.append((X[a, b], Y[a, b], G[a, b], max(v) if v else np.nan, len(v), R[a, b], D[a, b]))
    chi = lambda q, o=(0, 0): float(np.array([q[0] - o[0], q[1] - o[1]]) @ iv @ np.array([q[0] - o[0], q[1] - o[1]])); tr = [q for q in T if q[4] >= 2 and q[3] < 3.5]; rng = np.random.default_rng(1); n = cn = 0; h = half * .262 * .9
    while n < 50:
        o = rng.uniform(-h, h, 2)
        if chi(o) < 20: continue
        n += 1; cn += any(chi(q, o) < 5.99 for q in tr)
    i0 = np.unravel_index(np.argmin(X**2 + Y**2), X.shape); print('  star sigma %.2f px, other-night images %d, peaks S/N>=5 %d, absent on other nights %d, shifted places that pass %d/50; S/N at the exact place %.1f, masked share of cutout %.2f' % (sig, len(ot), len(T), len(tr), cn, G[i0], bad.mean()))
    for q in sorted(T, key=chi)[:8]: print('    E %.2f N %.2f chi2 %.1f S/N %.1f other nights max %.1f of %d  RA %.6f Dec %.6f' % (q[0], q[1], chi(q), *q[2:]), 'PASS' if chi(q) < 5.99 and q[4] >= 2 and q[3] < 3.5 else '')
    return dict(im=im, ccd=me[0][1], peaks=[tuple(map(float, q)) + (chi(q),) for q in sorted(T, key=chi)[:30]], ctl=cn, sig=sig, n_other=len(ot))
if __name__ == '__main__':
    P = json.load(open(sys.argv[1])); out = {}
    for im in sys.argv[2:]: out[im] = test(P[im], im)
    json.dump(out, open(p3_env.W + 'test_' + '_'.join(i[4:10] for i in sys.argv[2:3]) + '.json', 'w'), default=str)
