"""Second look (written after the rule test gave nothing): subtract other nights in the same filter, so that a source on top of a star or galaxy also shows.
Each z image is smoothed to a common width, put on the grid of the test image, scaled with catalog stars; the median of the other nights is taken away."""
from look import *; import pandas as pd; from scipy.ndimage import map_coordinates, shift as sh
def grid(c, z, r2, d2, E, N, cd):
    Mm = np.c_[(r2 - c[0]).ravel()[::97] * cd * 3600, (d2 - c[1]).ravel()[::97] * 3600]; M = np.c_[Mm, Mm[:, 0] ** 2, Mm[:, 0] * Mm[:, 1], Mm[:, 1] ** 2, np.ones(len(Mm))]; Y, X = np.unravel_index(np.arange(r2.size)[::97], r2.shape); K = np.linalg.lstsq(M, np.c_[X, Y], rcond=None)[0]
    e, n = E.ravel(), N.ravel(); P = np.c_[e, n, e * e, e * n, n * n, np.ones(e.size)] @ K; o = map_coordinates(z, [P[:, 1], P[:, 0]], order=3, cval=np.nan).reshape(E.shape); return o
def run(k, FW=6.0):
    ccd, t = IM[k]; c, H, L, h, xy, el = region(Time(t).mjd); cd = np.cos(np.radians(c[1])); half = int(h / .262) + 330
    a, R, De, hd = cut(ccd, *c, half); E, N = (R - c[0]) * cd * 3600, (De - c[1]) * 3600; cat = pd.read_csv('../cat_%s.csv' % ('A' if k == '180922z' else 'B')); star = cat[(cat.type == 'PSF') & cat.mag_z.between(17.3, 20.5)]
    M = np.c_[E.ravel()[::97], N.ravel()[::97], np.ones(E.size)[::97]]; Y, X = np.unravel_index(np.arange(E.size)[::97], E.shape); K = np.linalg.lstsq(M, np.c_[X, Y], rcond=None)[0]
    sx, sy = (np.c_[(star.ra - c[0]) * cd * 3600, (star.dec - c[1]) * 3600, np.ones(len(star))] @ K).T; g_ = (sx > 25) & (sy > 25) & (sx < a.shape[1] - 25) & (sy < a.shape[0] - 25); sx, sy, sm = sx[g_], sy[g_], star.mag_z.values[g_]
    def flat(z, fw): G, s, bad, sd = snmap(z, 1.75); s[bad] = np.nan; q = gaussian_filter(np.nan_to_num(s), np.sqrt(max(FW ** 2 - fw ** 2, 1.)) / 2.355); return q
    def scale(q): f = map_coordinates(np.nan_to_num(q), [sy, sx], order=1) / 10 ** (-.4 * (sm - 22.5)); f = f[f > 0]; return np.median(f), 1.48 * np.median(abs(f / np.median(f) - 1)) if len(f) else 9
    T = flat(a, hd['FWHM']); f0, e0 = scale(T); T = T / f0; oth = {}
    for de_, dn in ((0, 0), (-50, 20), (30, -12), (-85, 30)):
        for i, m in listing(c[0] + de_ / 3600 / cd, c[1] + dn / 3600):
            if '_z_' in m and i != ccd and not ('c4d_' + k[:6]) in m: oth[i] = m
    A_ = []; nm = []
    for i, m in list(oth.items())[:26]:
        z, r2, d2, h2 = cut(i, *c, half)
        if min(z.shape) < 200 or h2.get('FWHM', 9) > FW: continue
        q = grid(c, flat(z, h2['FWHM']), r2, d2, E, N, cd).astype('f4'); f, e = scale(q)
        if not np.isfinite(f) or f <= 0 or e > .1: continue
        A_.append(q / f); nm.append(m)
    A_ = np.array(A_); n = np.isfinite(A_).sum(0); ref = np.nanmedian(A_, 0); D = np.where(n >= 3, T - ref, np.nan)          # units: flux with 1 = z 22.5
    ii, jj = np.rint(N + h).astype(int), np.rint(E + h).astype(int); o = (ii >= 0) & (jj >= 0) & (ii < H.shape[0]) & (jj < H.shape[1]); W = np.where(o, H[np.clip(ii, 0, H.shape[0] - 1), np.clip(jj, 0, H.shape[1] - 1)], 0); in9 = W >= L[.99]
    ok = np.isfinite(D); sd = 1.48 * np.median(abs(D[ok] - np.median(D[ok]))); print(k, 'other z images', len(nm), 'usable share of 99% region', (ok & in9).sum() / in9.sum(), 'n median', np.median(n[in9]), '5 sigma z %.2f' % (22.5 - 2.5 * np.log10(5 * sd)), 'scale scatter', round(e0, 3))
    Q = np.nan_to_num(D) / sd; pk = (Q == maximum_filter(Q, 9)) & (Q > 4) & in9
    # noise grows on bright objects: allow 4% of the template there
    for y, x in zip(*np.where(pk)): print('   diff S/N %.1f  corrected for bright objects %.1f  z %.2f  E %.1f N %.1f  template z %.2f  width %.2f in95 %s' % (Q[y, x], D[y, x] / np.hypot(sd, .04 * maximum_filter(ref, 7)[y, x]), 22.5 - 2.5 * np.log10(D[y, x]), E[y, x], N[y, x], 22.5 - 2.5 * np.log10(max(ref[y, x], 1e-3)), width(a - np.median(a), x, y), W[y, x] >= L[.95]))
    s_ = np.hypot(sd, .04 * maximum_filter(np.nan_to_num(ref), 7)); 
    for mg in (21.4, 22.0, 22.2, 22.4, 22.6): print('   share of the orbit cloud where a source of z %.1f would stand at 5 sigma: %.3f' % (mg, W[ok & in9 & (10 ** (-.4 * (mg - 22.5)) > 5 * s_)].sum() / W[in9].sum()))
    np.savez_compressed(f'../diff_{k}.npz', D=(D / sd).astype('f4'), T=(T / sd).astype('f4'), ref=(ref / sd).astype('f4'), E=E.astype('f4'), N=N.astype('f4'), in9=in9, in95=W >= L[.95])
if __name__ == '__main__': run(sys.argv[1])
