"""Rule 3 on the difference of the two DECam nights. Night 1 sources are positive, night 2 sources negative.
  python decdiff.py [--inject] [--look]"""
import sys, pickle
import numpy as np
from decam import *
TILE, KH = 512, 5


def load(q, inj=()):
    n, exp = EXP[q]; h = sel(n, 'ooi'); d = h.data.astype(float); dq = sel(n, 'ood').data; w = WCS(h.header); s = SEE[q] / 2.355; zp = h.header['MAGZERO']
    for x, y, m in inj:
        X, Y = int(round(x)), int(round(y)); g = np.s_[Y - 12:Y + 13, X - 12:X + 13]; yy, xx = np.mgrid[Y - 12:Y + 13, X - 12:X + 13]; d[g] += 10**(.4 * (zp - m)) / (2 * np.pi * s * s) * np.exp(-((xx - x)**2 + (yy - y)**2) / 2 / s**2)
    return d, ((dq > 0) & (dq != 7)) | ~np.isfinite(d), w, zp, h.header['MJD-OBS'] + exp / 2 / 86400
SEE = [4.92, 5.29]


def flat(d, bad):
    k = 64; b = np.where(bad, np.nan, d); H, W = d.shape; c = b[:H // k * k, :W // k * k].reshape(H // k, k, W // k, k); g = np.nanmedian(c, axis=(1, 3)); g = median_filter(np.where(np.isfinite(g), g, np.nanmedian(g)), 5); yy, xx = np.indices(d.shape); return d - map_coordinates(g, [(yy + .5) / k - .5, (xx + .5) / k - .5], order=1, mode='nearest')


def difference(inj=((), ())):
    """Night 1 minus night 2 (night 1, the sharper one, convolved to night 2) on the grid of night 2."""
    a, ba, wa, za, ta = load(0, inj[0]); b, bb, wb, zb, tb = load(1, inj[1]); a, b = flat(a, ba), flat(b, bb); H, W = b.shape
    gy, gx = np.mgrid[0:H + 64:64, 0:W + 64:64]; u, v = wa.all_world2pix(*wb.all_pix2world(gx, gy, 0), 0); yy, xx = np.indices((H, W)); X, Y = [map_coordinates(q, [yy / 64, xx / 64], order=1) for q in (u, v)]; a = np.where(ba, 0, a); A = map_coordinates(a, [Y, X], order=3, cval=0); BA = map_coordinates(ba.astype(float), [Y, X], order=1, cval=1) > .02
    from scipy.ndimage import binary_dilation
    BA = binary_dilation(BA, iterations=KH); bad = BA | bb; D = np.zeros((H, W)); M = np.zeros((H, W)); wt = np.zeros((H, W)); sky = 1.4826 * np.median(np.abs(b[~bb])); K = [(i, j) for i in range(-KH, KH + 1) for j in range(-KH, KH + 1) if i * i + j * j <= KH * KH + 1]
    for y0 in range(0, H - 100, TILE // 2):
        for x0 in range(0, W - 100, TILE // 2):
            y1, x1 = min(H, y0 + TILE), min(W, x0 + TILE); pa = np.pad(A[max(0, y0 - KH):y1 + KH, max(0, x0 - KH):x1 + KH], ((KH if y0 == 0 else 0, KH if y1 + KH > H else 0), (KH if x0 == 0 else 0, KH if x1 + KH > W else 0))); pa = pa[:y1 - y0 + 2 * KH, :x1 - x0 + 2 * KH]; h, w = y1 - y0, x1 - x0; g = ~bad[y0:y1, x0:x1]; t = b[y0:y1, x0:x1]
            sig = np.sqrt(sky**2 + np.maximum(gaussian_filter(t, 1), 0) * GAIN + (.02 * t)**2); P = np.stack([pa[KH + i:KH + i + h, KH + j:KH + j + w][g] for i, j in K] + [np.ones(g.sum())]); s = sig[g]; y = t[g]; use = np.ones(len(y), bool)
            for _ in range(2):
                Q = P[:, use] / s[use]; c = np.linalg.solve(Q @ Q.T + np.eye(len(Q)) * 1e-6 * np.trace(Q @ Q.T) / len(Q), Q @ (y[use] / s[use])); r = (y - c @ P) / s; use = np.abs(r) < 5
            m = sum(c[k] * pa[KH + i:KH + i + h, KH + j:KH + j + w] for k, (i, j) in enumerate(K)) + c[-1]; ty, tx = [1 - np.abs(np.arange(n) + .5 - n / 2) / (n / 2) + 1e-3 for n in (h, w)]; q = np.outer(ty, tx); D[y0:y1, x0:x1] += q * (m - t); wt[y0:y1, x0:x1] += q; M[y0:y1, x0:x1] += q * sig**2
    D /= wt; var = M / wt; s = SEE[1] / 2.355; D[bad] = 0; iv = np.where(bad, 0, 1 / var); num = gaussian_filter(D * iv, s); den = gaussian_filter(iv, s); G = num / np.maximum(den, 1e-12); G[den < .4 * np.median(den)] = np.nan
    sn = num / np.sqrt(np.maximum(den, 1e-12)); k = 64; e = np.where(np.isfinite(G), sn, np.nan)[:H // k * k, :W // k * k].reshape(H // k, k, W // k, k); sd = median_filter(1.4826 * np.nanmedian(np.abs(e), axis=(1, 3)), 5); sn = sn / map_coordinates(sd, [(yy + .5) / k - .5, (xx + .5) / k - .5], order=1, mode='nearest'); sn[~np.isfinite(G)] = 0
    return sn, G, wb, zb, (ta, tb), b
GAIN = 1.0


def find(sn, G, w, zp, sign, lim=5.):
    q = sign * sn; p = np.argwhere((q == maximum_filter(q, 7)) & (q >= lim)); y, x = p.T; g = (y > 5) & (y < q.shape[0] - 6) & (x > 5) & (x < q.shape[1] - 6); y, x = y[g], x[g]; c = q[y, x]; f_ = lambda l, r: np.clip(.5 * (r - l) / np.maximum(2 * c - l - r, 1e-3), -.5, .5); X, Y = x + f_(q[y, x - 1], q[y, x + 1]), y + f_(q[y - 1, x], q[y + 1, x]); ra, de = w.all_pix2world(X, Y, 0); s = SEE[1] / 2.355; return dict(x=X, y=Y, ra=ra, de=de, sn=c, mag=zp - 2.5 * np.log10(np.maximum(sign * G[y, x], 1e-9) * 4 * np.pi * s * s))


def main():
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); cc = np.cos(np.radians(11.6)); R = difference(); sn, G, w, zp, T, b = R; C = orbits(S, 60000, 5, .05); c = []; E = []; N = []
    for t in T: ra, de, _, _ = C.middle(t, 'decam'); e, n = f.offsets(C.at(t, 'decam'), ra, de); c.append((ra, de)); E.append(e); N.append(n)
    E, N = np.array(E), np.array(N); s1, s2 = find(sn, G, w, zp, 1), find(sn, G, w, zp, -1); s = SEE[1] / 2.355; print('usable share', np.mean(sn != 0).round(3), 'difference sources, night 1, night 2:', len(s1['ra']), len(s2['ra']), 'depth of the difference about', round(float(zp - 2.5 * np.log10(5 * 1.4826 * np.nanmedian(np.abs(G)) * 4 * np.pi * s * s)), 2), flush=True); H, W = sn.shape
    if '--inject' in sys.argv:
        rng = np.random.default_rng(3); wn = [load(0)[2], load(1)[2]]
        for mag in (21.5, 22., 22.5, 23., 23.5):
            t = rng.integers(E.shape[1], size=100); of = np.c_[rng.uniform(-300, 150, 100), rng.uniform(-60, 130, 100)]; J = [(c[q][0] + (E[q][t] + of[:, 0]) / 3600 / cc, c[q][1] + (N[q][t] + of[:, 1]) / 3600) for q in (0, 1)]; P = [wn[q].all_world2pix(*J[q], 0) for q in (0, 1)]; ok = np.all([(x > 40) & (x < W - 40) & (y > 40) & (y < H - 40) for x, y in P], 0); r = difference([[(x, y, mag) for x, y, o in zip(*p, ok) if o] for p in P]); u = find(*r[:4], 1), find(*r[:4], -1); near = lambda u, q, k: np.hypot((u['ra'] - J[q][0][k]) * cc, u['de'] - J[q][1][k]) * 3600 < 1.; idx = np.where(ok)[0]
            pr = np.mean([any(near(u[0], 0, k)[i] and near(u[1], 1, k)[j] for i, j, _ in pairs(*u, E, N, c, of[k])[0]) for k in idx]); print('injected', mag, 'n', len(idx), 'night 1, night 2', *[round(float(np.mean([near(u[q], q, k).any() for k in idx])), 2) for q in (0, 1)], 'pair', round(float(pr), 2), flush=True)
    rng = np.random.default_rng(1); ct = []
    while len(ct) < 400:
        of = rng.uniform(-900, 900), rng.uniform(-300, 400)
        if np.hypot(*of) < 90: continue
        ok = all(5 < v < m - 5 for q in (0, 1) for se in (-1, 1) for z in (-1, 1) for v, m in zip(w.all_world2pix(c[q][0] + (of[0] + se * 45) / 3600 / cc, c[q][1] + (of[1] + z * 32) / 3600, 0), (W, H)))
        if ok: ct.append(len(pairs(s1, s2, E, N, c, of)[0]))
    ct = np.array(ct); print('shifted places with at least one pair:', (ct > 0).sum(), 'of', len(ct), flush=True)
    if '--look' in sys.argv:
        for q, (u, sg) in enumerate(((s1, 1), (s2, -1))):
            px = w.all_world2pix(c[q][0] + E[q][:3000] / 3600 / cc, c[q][1] + N[q][:3000] / 3600, 0); print('night', q + 1, 'share of the region with usable pixels', np.mean(sn[np.rint(px[1]).astype(int), np.rint(px[0]).astype(int)] != 0).round(3))
            for i in range(len(u['ra'])):
                e, n = (u['ra'][i] - c[q][0]) * cc * 3600, (u['de'][i] - c[q][1]) * 3600; d = np.hypot(E[q] - e, N[q] - n).min()
                if d < 4: print('  one-night source E,N', round(e, 1), round(n, 1), 'to nearest orbit', round(d, 1), 'S/N', round(u['sn'][i], 1), 'mag', round(u['mag'][i], 2), 'ra dec', round(u['ra'][i], 6), round(u['de'][i], 6), 'xy', round(u['x'][i], 1), round(u['y'][i], 1))
        pr, cnt = pairs(s1, s2, E, N, c); print('TARGET pairs:', len(pr), 'one-night sources in the boxes', cnt)
        for i, j, r in pr: print('  PAIR residual', round(r, 2), [(round(float(u['ra'][k]), 6), round(float(u['de'][k]), 6), round(float(u['sn'][k]), 1), round(float(u['mag'][k]), 2)) for u, k in ((s1, i), (s2, j))])


if __name__ == '__main__': main()
