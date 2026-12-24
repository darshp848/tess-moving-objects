"""p3_hyptest.py : the written test of the six 2022 hypotheses. For each hypothesis and each z exposure of 2022-09-10 and 2022-10-09: is the place on a good pixel,
the highest smoothed S/N inside the ellipse (chi2 < 5.99), its fitted position and width, and the S/N at that same sky place in every other exposure (same night and other nights)."""
import p3_env, pix, json, time, numpy as np, p3_multi as M
from scipy.optimize import least_squares
H = json.load(open(p3_env.W + 'hyp.json')); A = pix.A; out = []
def chips_at(ra, de): return M.lst(round(ra, 4), round(de, 4))
def fitpos(s, w, xi, yi, sg):
    n = 6; b = s[yi - n:yi + n + 1, xi - n:xi + n + 1]
    if b.shape != (13, 13): return None
    yy, xx = np.indices(b.shape) - n; no = 1.48 * np.median(abs(b - np.median(b))) + 1e-9
    r = least_squares(lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / sg**2) + p[3] - b) / no).ravel(), [b[n, n], 0, 0, 0]); C = np.linalg.inv(r.jac.T @ r.jac); ra, de = map(float, w.all_pix2world(xi + r.x[1], yi + r.x[2], 0)); return ra, de, float(np.hypot(*np.sqrt(np.diag(C))[1:3]) * .262 / 1.414), float(r.x[0] / np.sqrt(C[0, 0])), M.width(s, xi, yi, sg)
for k, h in enumerate(H):
    print('== H%d (June 29 S/N %.1f, refit chi2 %.2f)' % (k + 1, h['cand'][2], h['chi2']), flush=True); rec = dict(h=k + 1, im={})
    for t, p in h['pred'].items():
        L = chips_at(p['ra'], p['dec']); me = [(i, v) for i, v in L.items() if M.same(i, t)]
        if not me: print('   %s: place not on a chip of this exposure (viewer)' % t[4:]); rec['im'][t] = None; continue
        G, B, w, sg, s = M.smap(me[0][1][0], me[0][1][1], True); x0, y0 = map(float, w.all_world2pix(p['ra'], p['dec'], 0)); xi, yi = int(round(x0)), int(round(y0))
        if not (25 <= xi < G.shape[1] - 25 and 25 <= yi < G.shape[0] - 25) or B[yi - 8:yi + 9, xi - 8:xi + 9].any(): print('   %s: place off the chip or masked (x %.0f y %.0f)' % (t[4:], x0, y0)); rec['im'][t] = None; continue
        iv = np.linalg.inv(np.array(p['cov'])); yy, xx = np.mgrid[yi - 24:yi + 25, xi - 24:xi + 25]; R, D = w.all_pix2world(xx, yy, 0); cd = np.cos(np.radians(p['dec'])); E = (R - p['ra']) * cd * 3600; N = (D - p['dec']) * 3600; chi = iv[0, 0] * E * E + 2 * iv[0, 1] * E * N + iv[1, 1] * N * N; g = np.where(chi < 5.99, G[yi - 24:yi + 25, xi - 24:xi + 25], -99); j = np.unravel_index(g.argmax(), g.shape); px, py = int(xx[j]), int(yy[j]); f = fitpos(s, w, px, py, sg)
        oth = []
        for i, v in L.items():
            if M.same(i, t): continue
            try: G2, B2, w2, sg2, _ = M.smap(v[0], v[1])
            except Exception: continue
            x2, y2 = map(float, w2.all_world2pix(f[0] if f else R[j], f[1] if f else D[j], 0)); a, b = int(round(x2)), int(round(y2))
            if 3 <= a < G2.shape[1] - 3 and 3 <= b < G2.shape[0] - 3 and not B2[b, a]: oth.append((i[4:17], v[2], round(float(G2[b - 2:b + 3, a - 2:a + 3].max()), 1)))
        print('   %s: S/N at the exact place %.1f; highest in the ellipse %.1f at E %.2f N %.2f (chi2 %.1f)' % (t[4:], G[yi, xi], g[j], E[j], N[j], chi[j]) + (' fit RA %.6f Dec %.6f +- %.2f amp S/N %.1f width %.2f' % f if f else '') + ' star fwhm %.2f"' % (sg * 2.355 * .262)); print('        same sky place elsewhere:', ' '.join('%s%s:%.1f' % o for o in sorted(oth)), flush=True)
        rec['im'][t] = dict(exact=float(G[yi, xi]), best=float(g[j]), E=float(E[j]), N=float(N[j]), chi=float(chi[j]), fit=f, other=oth, chip=me[0][1][1])
    out.append(rec)
json.dump(out, open(p3_env.W + 'hyptest.json', 'w'))
