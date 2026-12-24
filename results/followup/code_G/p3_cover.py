"""p3_cover.py pred.json IMAGE [IMAGE...] : share of the predicted distribution (Gaussian, truncated at chi2 < 5.99) that falls on an unmasked pixel of each exposure, of two, of all; and the z depth of the chips."""
import p3_env, pix, sys, json, numpy as np, p3_multi as M
P = json.load(open(sys.argv[1])); ims = sys.argv[2:]; rng = np.random.default_rng(3); ok = {}
pr = P[ims[0]]; V = np.array(pr['cov']); z = rng.multivariate_normal([0, 0], V, 6000); z = z[np.einsum('ni,ij,nj->n', z, np.linalg.inv(V), z) < 5.99]
for im in ims:
    a0, d0 = P[im]['ra'], P[im]['dec']; cd = np.cos(np.radians(d0)); R = a0 + z[:, 0] / 3600 / cd; D = d0 + z[:, 1] / 3600; got = np.zeros(len(z), bool); chips = {(i, v[0], v[1]) for k, L in M.LST.items() for i, v in L.items() if M.same(i, im)}
    for (i, y, c) in chips:
        G, B, w, sg, s = M.smap(y, c); x, yy = w.all_world2pix(R, D, 0); xi, yi = np.round(x).astype(int), np.round(yy).astype(int); inn = (xi >= 8) & (xi < G.shape[1] - 8) & (yi >= 8) & (yi < G.shape[0] - 8); g = np.zeros(len(z), bool); g[inn] = ~B[yi[inn], xi[inn]]; got |= g
    ok[im] = got; print(im, 'chips', len(chips), 'share of the ellipse on good pixels %.2f' % got.mean())
A = np.array(list(ok.values())); print('on at least one: %.2f, on at least two: %.2f, on all: %.2f' % ((A.sum(0) >= 1).mean(), (A.sum(0) >= 2).mean(), A.all(0).mean()))
