"""How deep is the test? Artificial sources (a real star of the image, scaled, with 0.37 arcsec trail) at places drawn from the orbit cloud, judged by the written rule.
Also lists every peak with S/N 4 to 5 in the 99% region that is not in the Legacy catalog. python inj.py 180922z"""
from look import *; import pandas as pd; from scipy.ndimage import shift as sh, map_coordinates
def run(k, n=600):
    ccd, t = IM[k]; c, H, L, h, xy, el = region(Time(t).mjd); cd = np.cos(np.radians(c[1])); half = int(h / .262) + 330
    a, R, De, hd = cut(ccd, *c, half); sig = hd['FWHM'] / 2.355; sn, s, bad, sd = snmap(a, sig); E, N = (R - c[0]) * cd * 3600, (De - c[1]) * 3600
    M = np.c_[E.ravel()[::97], N.ravel()[::97], np.ones(E.size)[::97]]; Y, X = np.unravel_index(np.arange(E.size)[::97], E.shape); K = np.linalg.lstsq(M, np.c_[X, Y], rcond=None)[0]; Ki = np.linalg.inv(K[:2])
    cat = pd.read_csv('../cat_%s.csv' % ('A' if k == '180922z' else 'B')); cat['E'], cat['N'] = (cat.ra - c[0]) * cd * 3600, (cat.dec - c[1]) * 3600; q = np.c_[cat.E, cat.N, np.ones(len(cat))] @ K; cat['x'], cat['y'] = q.T
    cat = cat[(cat.x > 20) & (cat.y > 20) & (cat.x < a.shape[1] - 20) & (cat.y < a.shape[0] - 20)]
    G = map_coordinates(sn * sd, [cat.y, cat.x], order=1); st = (cat.type == 'PSF') & (cat.mag_z.between(17.5, 20.5)); 
    pf = np.median((-2.5 * np.log10(np.clip(G, 1e-9, None)) - cat.mag_z)[st]) ; sc = 1.48 * np.median(abs((-2.5 * np.log10(np.clip(G, 1e-9, None)) - cat.mag_z)[st] + -pf)); m5 = -2.5 * np.log10(5 * sd) - pf
    # best star for the stamp: bright, no neighbour
    b = cat[st & cat.mag_z.between(17.2, 19)]; b = b.assign(nn=[np.sort(np.hypot(cat.x[cat.mag_z < 22.5] - x, cat.y[cat.mag_z < 22.5] - y))[1] for x, y in zip(b.x, b.y)]); b = b[(b.x > 40) & (b.y > 40)].sort_values('nn').iloc[-1]; rr = 14; x0, y0 = int(round(b.x)), int(round(b.y)); S = s[y0 - rr:y0 + rr + 1, x0 - rr:x0 + rr + 1].copy(); dx0, dy0, zs = b.x - x0, b.y - y0, b.mag_z; S -= np.median(np.r_[S[0], S[-1], S[:, 0], S[:, -1]])
    print(k, 'stars', st.sum(), 'zero point scatter', round(sc, 3), '5 sigma z (AB) %.2f' % m5, 'stamp star z', b.mag_z, 'neighbour px', round(b.nn, 1))
    # best S/N on other nights, carried to this image's pixels
    used = json.load(open(f'../cand_{k}.json'))['used']; oth = {}
    for de_, dn in ((0, 0), (-50, 20), (30, -12), (-85, 30)):
        for i, m in listing(c[0] + de_ / 3600 / cd, c[1] + dn / 3600): oth[m] = i
    B = np.full(a.shape, -9.); C = np.zeros(a.shape, int); BZ = B.copy()
    for m in used:
        z, r2, d2, h2 = cut(oth[m], *c, half)
        if min(z.shape) < 60: continue
        g, _, bd, _ = snmap(z, h2.get('FWHM', 4.2) / 2.355); g = maximum_filter(np.where(bd, -99, g), footprint=np.hypot(*np.mgrid[-2:3, -2:3]) <= 2.3)
        Mm = np.c_[(r2 - c[0]).ravel()[::97] * cd * 3600, (d2 - c[1]).ravel()[::97] * 3600, np.ones(r2.size)[::97]]; Y2, X2 = np.unravel_index(np.arange(r2.size)[::97], r2.shape); K2 = np.linalg.lstsq(Mm, np.c_[X2, Y2], rcond=None)[0]
        P2 = np.c_[E.ravel(), N.ravel(), np.ones(E.size)] @ K2; ix, iy = np.rint(P2).astype(int).T; o = (ix >= 3) & (iy >= 3) & (ix < z.shape[1] - 3) & (iy < z.shape[0] - 3); v = np.full(E.size, -99.); v[o] = g[iy[o], ix[o]]; v = v.reshape(E.shape); ok = v > -50; C += ok; B = np.maximum(B, v)
    np.savez_compressed(f'../maps_{k}.npz', sn=sn.astype('f4'), B=B.astype('f4'), C=C, E=E, N=N, s=s.astype('f4'))
    ii, jj = np.rint(N + h).astype(int), np.rint(E + h).astype(int); o = (ii >= 0) & (jj >= 0) & (ii < H.shape[0]) & (jj < H.shape[1]); D = np.where(o, H[np.clip(ii, 0, H.shape[0] - 1), np.clip(jj, 0, H.shape[1] - 1)], 0); in9 = D >= L[.99]
    print('share of the 99%% region where other nights stay below 3.5: %.3f; with 5 or more images: %.3f' % ((B < 3.5)[in9].mean(), (C >= 5)[in9].mean()))
    pk = (sn == maximum_filter(sn, 7)) & (sn >= 4) & in9; print('peaks S/N>=4 in the 99% region without catalog source within 1 arcsec, or absent on other nights:')
    for y, x in zip(*np.where(pk)):
        j = np.hypot(cat.x - x, cat.y - y); w = j.idxmin()
        if j.min() > 3.8 or B[y, x] < 3.5: print('   S/N %.1f other %.1f n %d E %.1f N %.1f RA %.5f Dec %.5f nearest catalog %.1f arcsec z %.1f in95 %s width %.2f' % (sn[y, x], B[y, x], C[y, x], E[y, x], N[y, x], R[y, x], De[y, x], j.min() * .262, cat.mag_z[w], D[y, x] >= L[.95], width(s, x, y)))
    rng = np.random.default_rng(3); w = xy[rng.integers(len(xy), size=n)]; P = np.c_[w, np.ones(n)] @ K; tr = np.linspace(-.5, .5, 5)[:, None] * 0.367 * (np.array([[-.98, -.2]]) @ K[:2]); out = {}
    for mg in (21.0, 21.4, 21.8, 22.0, 22.2, 22.4, 22.6, 22.8, 23.0):
        det = strict = loose = 0
        for px, py in P:
            ix, iy = int(round(px)), int(round(py))
            if not (rr + 8 < ix < a.shape[1] - rr - 9 and rr + 8 < iy < a.shape[0] - rr - 9): continue
            st_ = np.mean([sh(np.pad(S, 8), (py - iy + b_[1] - dy0, px - ix + b_[0] - dx0), order=1) for b_ in tr], 0)
            g = (sn * sd)[iy - rr - 8:iy + rr + 9, ix - rr - 8:ix + rr + 9] + gaussian_filter(st_ * 10 ** (-.4 * (mg - zs)), sig); g = g / sd; q = g[rr + 8 - 3:rr + 8 + 4, rr + 8 - 3:rr + 8 + 4]; u, v = np.unravel_index(q.argmax(), q.shape); yy, xx = iy + u - 3, ix + v - 3
            pk_ = q.max() >= 5 and 0 < u < 6 and 0 < v < 6; det += pk_; strict += pk_ and B[yy, xx] < 3.5 and C[yy, xx] >= 5; loose += pk_ and q.max() > 1.5 * sn[yy, xx] and q.max() - sn[yy, xx] > 4
        out[mg] = (round(det / n, 3), round(strict / n, 3)); print('  z %.1f: S/N>=5 at the place %.3f, passes the written rule %.3f, clearly brighter than without it %.3f' % (mg, det / n, strict / n, loose / n), flush=True)
    return out
if __name__ == '__main__': run(sys.argv[1])
