"""A33, CFHT 18 July 2014: the stars are trailed, so an empirical star shape is used as the filter. Depth, tie to Gaia, search of the region, sum of the three, moved regions."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import tie, ours; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from scipy.ndimage import shift as sh, maximum_filter, map_coordinates; from scipy.signal import fftconvolve; import sep
S = os.environ['S']; O = json.load(open(S + '/ours0.json'))['A33']; IDS = ('1728522', '1728523', '1728524'); N = 14
class T:
    def __init__(s, x):
        h = x.header; s.px = .372; s.exp = float(h['EXPTIME']); s.mjd = Time(h['DATE-OBS'] + 'T' + h['UTC-OBS']).mjd + s.exp / 172800; d = x.data.astype('f4'); s.d, s.bad, s.w = tie.binned(d, (d <= 0) | (d > 60000), WCS(h)); s.name = h['EXTNAME']; b = sep.Background(s.d.copy(order='C'), mask=s.bad, bw=64, bh=64); s.a = s.d - b.back(); s.a[s.bad] = 0; ny, nx = s.a.shape
        G = tie.gaia(*[round(float(v), 2) for v in s.w.all_pix2world([[nx / 2, ny / 2]], 0)[0]]); dt = 2000 + (s.mjd - 51544.5) / 365.25 - 2016; s.G = np.c_[G[:, 0] + G[:, 2] * dt / 3.6e6 / np.cos(np.radians(G[:, 1])), G[:, 1] + G[:, 3] * dt / 3.6e6, G[:, 4]]; xy = s.w.all_world2pix(s.G[:, :2], 0)
        K = np.exp(-np.add.outer(np.arange(-N, N + 1)**2 / 1.8**2, np.arange(-N, N + 1)**2 / 4.5**2) / 2); K /= K.sum()
        for rnd in range(3):                                # shape from bright lone stars, centred by the filter itself
            m = fftconvolve(s.a, K[::-1, ::-1], 'same'); st = []; P = []
            for (x_, y_), g in zip(xy, s.G):
                i, j = int(round(x_)), int(round(y_)); r = 10 if rnd == 0 else 4
                if not (N + 14 < i < nx - N - 14 and N + 14 < j < ny - N - 14) or not 15.5 < g[2] < 20.: continue
                b = m[j - r:j + r + 1, i - r:i + r + 1]; q = np.unravel_index(b.argmax(), b.shape); jj, ii = j + q[0] - r, i + q[1] - r; c = m[jj - 1:jj + 2, ii - 1:ii + 2]; fx = .5 * (c[1, 0] - c[1, 2]) / (c[1, 0] - 2 * c[1, 1] + c[1, 2]); fy = .5 * (c[0, 1] - c[2, 1]) / (c[0, 1] - 2 * c[1, 1] + c[2, 1])
                if abs(fx) > 1 or abs(fy) > 1: continue
                P.append((ii + fx, jj + fy, *g, c[1, 1])); v = s.a[jj - N:jj + N + 1, ii - N:ii + N + 1]
                if g[2] < 18.5 and not s.bad[jj - N:jj + N + 1, ii - N:ii + N + 1].any(): v = sh(v, (-fy, -fx), order=3); st.append(v / v.sum())
            K = np.median(st, 0); e = np.r_[K[0], K[-1], K[:, 0], K[:, -1]]; K = np.clip(K - np.median(e), 0, None); K[K < .004 * K.max()] = 0; K /= K.sum()
            P = np.array(P); A = np.c_[np.ones(len(P)), P[:, 0] / 500 - 1, P[:, 1] / 500 - 1]; w0 = s.w.all_pix2world(P[:, :2], 0); cd = np.cos(np.radians(P[:, 3])); D = np.c_[(P[:, 2] - w0[:, 0]) * cd, P[:, 3] - w0[:, 1]] * 3600; k = np.hypot(*(D - np.median(D, 0)).T) < 1.
            if os.environ.get("DBG"): print(rnd, len(P), len(st), np.round(D[:12], 2).tolist(), k.sum())
            for _ in range(8): B = np.linalg.lstsq(A[k], D[k], rcond=None)[0]; r_ = D - A @ B; sc = 1.4826 * np.median(abs(r_[k]), 0) + .01; k = (abs(r_) < 3 * sc).all(1)
            s.B, s.sc, s.nt, s.nst = B, sc, int(k.sum()), len(st); s.Hi = np.linalg.inv(A[k].T @ A[k]); xy = s.pix(s.G[:, 0], s.G[:, 1])
        s.K = K; good = (~s.bad).astype('f4'); s.m = fftconvolve(s.a, K[::-1, ::-1], 'same') / (K**2).sum(); s.m[fftconvolve(good, K[::-1, ::-1], 'same') < .97] = np.nan; v = s.m[np.isfinite(s.m)][::17]; s.sd = 1.4826 * np.median(abs(v - np.median(v))); s.m -= np.median(v)
        z = [p[4] + 2.5 * np.log10(p[5] / (K**2).sum() / s.exp) for p, q in zip(P, k) if q and 17 < p[4] < 19.5]; s.zp = float(np.median(z)); s.zpc = float(h['PHOT_C']) - .1 * (float(h['AIRMASS']) - 1); s.lim5 = s.zpc - 2.5 * np.log10(5 * s.sd / s.exp); s.sn = s.m / s.sd
    def pix(s, ra, de):
        ra, de = np.atleast_1d(ra), np.atleast_1d(de); p = s.w.all_world2pix(np.c_[ra, de], 0)
        for _ in range(3): c = np.c_[np.ones(len(p)), p[:, 0] / 500 - 1, p[:, 1] / 500 - 1] @ s.B / 3600; p = s.w.all_world2pix(np.c_[ra - c[:, 0] / np.cos(np.radians(de)), de - c[:, 1]], 0)
        return p
    def at(s, x, y, o=1): return map_coordinates(np.nan_to_num(s.sn, nan=-99), [y, x], order=o, cval=-99)
if __name__ == '__main__':
    A = {}
    for i in IDS:
        A[i] = []
        for x in fits.open(f'{S}/cfht/{i}.fits'):
            if x.data is None or x.data.ndim != 2: continue
            try: A[i].append(T(x))
            except Exception as e: print(i, x.header['EXTNAME'], x.shape, 'not usable:', repr(e)[:60])
    for i in IDS:
        for t in A[i]: yy, xx = np.mgrid[-N:N + 1, -N:N + 1]; cxx, cyy, cxy = (t.K * xx**2).sum(), (t.K * yy**2).sum(), (t.K * xx * yy).sum(); w = np.sqrt(np.linalg.eigvalsh([[cxx, cxy], [cxy, cyy]])) * .372; print(i, t.name, t.a.shape, 'star shape 1 sigma %.2f x %.2f"' % (w[1], w[0]), 'stars', t.nst, 'lim5 r %.2f' % t.lim5, '(G zero point %.2f, header %.2f)' % (t.zp, t.zpc), 'gaia', t.nt, t.sc.round(3), 'mid', Time(t.mjd, format='mjd').isot, flush=True)
    T0 = [A[i][0].mjd + 2400000.5 for i in IDS]; q = ours.place(O, T0, 'T14'); c = np.cos(np.radians(q[0]['dec'])); pa = np.radians(q[0]['pa']); al = np.arange(-126, 126.01, .15); ac = np.arange(-3, 3.01, .15); g = np.stack(np.meshgrid(al, ac, indexing='ij')); E, Nn = g[0] * np.sin(pa) + g[1] * np.cos(pa), g[0] * np.cos(pa) - g[1] * np.sin(pa)
    def look(dE, dN):
        R = []
        for i, p in zip(IDS, q):
            b = np.full(E.size, -99.)
            for t in A[i]: x = t.pix(p['ra'] + (E.ravel() + dE) / c / 3600, p['dec'] + (Nn.ravel() + dN) / 3600); v = t.at(x[:, 0], x[:, 1]); b = np.maximum(b, v)
            R.append(b.reshape(E.shape))
        return np.array(R)
    W = np.array([10**(-.4 * (23.5 - 25)) / A[i][0].sd for i in IDS])  # weight = expected S/N, relative
    def best(R):
        ok = (R > -50).all(0); Z = np.where(ok, (R * W[:, None, None]).sum(0) / np.sqrt((W**2).sum()), -99); Zs = np.where((R > 25).any(0), -99, Z); pk = np.argwhere((Zs == maximum_filter(Zs, 9)) & (Zs > 4.5)); return ok.mean(), sorted([(round(float(Zs[a, b]), 2), round(float(al[a]), 1), round(float(ac[b]), 1), *[round(float(v), 1) for v in R[:, a, b]]) for a, b in pk], reverse=True)
    m0 = [10**(.4 * (t[0].lim5 - 23.5)) * 5 for t in A.values()]; print('expected S/N for r 23.5:', np.round(m0, 1), 'sum %.1f' % np.sqrt(np.sum(np.square(m0)))); o, b = best(look(0, 0)); print('region on good pixels %.2f; peaks of the moving sum:' % o)
    for z in b: print('  ', z)
    json.dump(dict(ok=o, peaks=b), open(S + '/q/cfht14b.json', 'w')); rng = np.random.default_rng(3); H = []
    for _ in range(120): r, f = rng.uniform(8, 70), rng.uniform(0, 2 * np.pi); o_, b_ = best(look(r * np.cos(f), (8 if np.sin(f) >= 0 else -8) + r * np.sin(f))); H.append((round(float(o_), 2), len(b_), b_[:3]))
    json.dump(H, open(S + '/q/cfht14b_moved.json', 'w')); st = [any(z[0] >= 6 and min(z[3:]) > 0 for z in h[2]) for h in H]; print('moved regions with any peak >= 6: %d of %d' % (sum(st), len(st)), 'number of peaks per region', np.mean([h[1] for h in H]))
