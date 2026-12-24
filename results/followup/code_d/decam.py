"""Two DECam VR images one night apart, CCD S1: sources that are in one night only, and pairs that fit one orbit of the cloud. Rule 3."""
import sys, json, pickle
sys.path[:0] = ['/home/user/fu', '/home/user/fu/tools/b', '/home/user/tess-moving-objects/results/followup/code_d']
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, median_filter, map_coordinates, zoom
from scipy.spatial import cKDTree
from zs import D0, f, known
from zs2 import orbits
import warnings; warnings.filterwarnings('ignore')
EXP = [('c4d_190111_024313', 450.), ('c4d_190112_024202', 520.)]
sel = lambda n, k: next(q for q in fits.open(D0 / 'dec' / f'{n}_{k}_25.fits') if q.data is not None and q.data.ndim == 2)


class Im:
    def __init__(self, n, exp, inj=None):
        h = sel(n, 'ooi'); d = h.data.astype(float); self.h = h.header; self.w = WCS(h.header); q = sel(n, 'ood').data if (D0 / 'dec' / f'{n}_ood_25.fits').exists() else np.zeros(d.shape); self.exp = exp; self.zp = h.header['MAGZERO']; bad = ~np.isfinite(d) | ((q > 0) & (q != 7))
        self.t = h.header['MJD-OBS'] + exp / 2 / 86400; self.seeing = self.star_width(d, bad) if inj is None else inj[0]; s = self.seeing / 2.355
        if inj is not None:
            for x, y, m in inj[1]:
                X, Y = int(round(x)), int(round(y)); g = np.s_[Y - 12:Y + 13, X - 12:X + 13]; yy, xx = np.mgrid[Y - 12:Y + 13, X - 12:X + 13]; v = 10**(.4 * (self.zp - m)) / (2 * np.pi * s * s) * np.exp(-((xx - x)**2 + (yy - y)**2) / 2 / s**2); d[g] += v
        k = 32; b = np.where(bad, np.nan, d); c = b[:b.shape[0] // k * k, :b.shape[1] // k * k].reshape(b.shape[0] // k, k, b.shape[1] // k, k); g = np.nanmedian(c, axis=(1, 3)); g = median_filter(np.where(np.isfinite(g), g, np.nanmedian(g)), 5); yy, xx = np.indices(d.shape); bg = map_coordinates(g, [(yy + .5) / k - .5, (xx + .5) / k - .5], order=1, mode='nearest')
        a = np.where(bad, 0, d - bg); w = gaussian_filter((~bad).astype(float), s); self.G = np.where(w > .5, gaussian_filter(a, s), np.nan); self.a = a; self.bad = bad; e = self.G[:self.G.shape[0] // 64 * 64, :self.G.shape[1] // 64 * 64].reshape(self.G.shape[0] // 64, 64, -1, 64); med = np.nanmedian(e, axis=(1, 3), keepdims=True); sd = 1.4826 * np.nanmedian(np.abs(e - med), axis=(1, 3)); sd = median_filter(sd, 5); self.sd = map_coordinates(sd, [(yy + .5) / 64 - .5, (xx + .5) / 64 - .5], order=1, mode='nearest'); self.sn = self.G / self.sd; self.s = s; self.apcor = 1 / (4 * np.pi * s * s)
        self.depth = float(self.zp - 2.5 * np.log10(5 * np.median(self.sd) / self.apcor))

    @staticmethod
    def star_width(d, bad):
        a = d - np.nanmedian(d); G = gaussian_filter(np.where(bad, 0, a), 1.5); n = 1.48 * np.median(np.abs(G)); p = np.argwhere((G == maximum_filter(G, 15)) & (G > 40 * n) & (G < 400 * n)); w = []
        for y, x in p[:400]:
            if 15 < y < d.shape[0] - 15 and 15 < x < d.shape[1] - 15:
                s = a[y - 10:y + 11, x - 10:x + 11]
                if bad[y - 10:y + 11, x - 10:x + 11].any(): continue
                r = np.hypot(*np.mgrid[-10:11, -10:11]); s = s - np.median(s[r > 8]); pk = np.sort(s[r < 2])[-3:].mean(); w.append(2 * np.sqrt((s > pk / 2)[r < 7].sum() / np.pi))
        return float(np.median(w))

    def sources(self, lim=5.):
        q = np.nan_to_num(self.sn, nan=-9); p = np.argwhere((q == maximum_filter(q, 7)) & (q >= lim)); y, x = p.T; g = (y > 5) & (y < q.shape[0] - 6) & (x > 5) & (x < q.shape[1] - 6); y, x = y[g], x[g]; c = q[y, x]; px = .5 * (q[y, x + 1] - q[y, x - 1]) / np.maximum(2 * c - q[y, x + 1] - q[y, x - 1], 1e-3); py = .5 * (q[y + 1, x] - q[y - 1, x]) / np.maximum(2 * c - q[y + 1, x] - q[y - 1, x], 1e-3); X, Y = x + np.clip(px, -.5, .5), y + np.clip(py, -.5, .5); ra, de = self.w.all_pix2world(X, Y, 0)
        # width: ratio of the matched S/N to that with a filter 1.6 times wider is a size measure
        return dict(x=X, y=Y, ra=ra, de=de, sn=c, mag=self.zp - 2.5 * np.log10(np.maximum(self.G[y, x], 1e-9) / self.apcor))

    def at(self, ra, de, rad=.6):
        """Largest S/N within rad arcsec."""
        x, y = self.w.all_world2pix(ra, de, 0); out = np.full(len(x), np.nan)
        for i, (u, v) in enumerate(zip(x, y)):
            if not (4 < u < self.sn.shape[1] - 5 and 4 < v < self.sn.shape[0] - 5): continue
            X, Y = int(round(u)), int(round(v)); g = self.sn[Y - 3:Y + 4, X - 3:X + 4]; r = np.hypot(*np.meshgrid(np.arange(X - 3, X + 4) - u, np.arange(Y - 3, Y + 4) - v)) * .263 < rad; out[i] = np.nanmax(np.where(r, g, np.nan)) if np.isfinite(g[r]).any() else np.nan
        return out


def single(A, B, stat=3.5):
    """Sources of A that are absent in B at the same place."""
    s = A.sources(); o = B.at(s['ra'], s['de']); g = np.isfinite(o) & (o < stat); return {k: v[g] for k, v in s.items()} | dict(other=o[g]), len(g)


def pairs(s1, s2, E, N, c, off=(0., 0.), tol=2., dm=.4):
    """Pairs within tol arcsec of one orbit. E, N: (2, n) offsets from centres c."""
    P = [np.c_[(s['ra'] - q[0]) * np.cos(np.radians(q[1])) * 3600 - off[0], (s['de'] - q[1]) * 3600 - off[1]] for s, q in zip((s1, s2), c)]; T = cKDTree(np.c_[E[0], N[0], E[1], N[1]]); g = [np.where((p[:, 0] > e.min() - 3) & (p[:, 0] < e.max() + 3) & (p[:, 1] > n.min() - 3) & (p[:, 1] < n.max() + 3))[0] for p, e, n in zip(P, E, N)]; out = []
    for i in g[0]:
        for j in g[1]:
            if abs(s1['mag'][i] - s2['mag'][j]) > dm: continue
            d, k = T.query(np.r_[P[0][i], P[1][j]], k=20); r = np.maximum(np.hypot(E[0][k] - P[0][i, 0], N[0][k] - P[0][i, 1]), np.hypot(E[1][k] - P[1][j, 0], N[1][k] - P[1][j, 1])).min()
            if r < tol: out.append((i, j, float(r)))
    return out, [len(q) for q in g]


def main():
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); I = [Im(n, e) for n, e in EXP]; C = orbits(S, 60000, 5, .05); c = []; E = []; N = []
    for m in I: ra, de, L, W = C.middle(m.t, 'decam'); e, n = f.offsets(C.at(m.t, 'decam'), ra, de); c.append((ra, de)); E.append(e); N.append(n); x, y = m.w.all_world2pix(ra, de, 0); print('image', round(m.t, 5), 'seeing px', round(m.seeing, 2), 'zp', m.zp, '5-sigma depth', round(m.depth, 2), 'shape', m.sn.shape, 'centre of region at pixel', round(float(x)), round(float(y)), 'region', round(L, 2), round(W, 2), 'EXPTIME', m.h.get('EXPTIME'), m.h.get('OBJECT'), m.h.get('DATE-OBS'), flush=True)
    E, N = np.array(E), np.array(N); (s1, n1), (s2, n2) = single(*I), single(*I[::-1]); print('sources', n1, n2, 'in one night only', len(s1['ra']), len(s2['ra']))
    a0, b0 = I[0].sources(12), I[1].sources(12); cc = np.cos(np.radians(11.6)); d, k = cKDTree(np.c_[b0['ra'] * cc, b0['de']] * 3600).query(np.c_[a0['ra'] * cc, a0['de']] * 3600); g = d < .7; print('common stars', g.sum(), 'offset E,N (")', round(float(np.median((a0['ra'] - b0['ra'][k])[g]) * cc * 3600), 3), round(float(np.median((a0['de'] - b0['de'][k])[g]) * 3600), 3), 'mag', round(float(np.median((a0['mag'] - b0['mag'][k])[g])), 3))
    if '--inject' in sys.argv:
        rng = np.random.default_rng(3)
        for mag in (21.5, 22., 22.5, 23., 23.5, 24.):
            t = rng.integers(E.shape[1], size=60); of = np.c_[rng.uniform(-300, 150, 60), rng.uniform(-60, 130, 60)]; J = []; P = []
            for q, m in enumerate(I): ra, de = c[q][0] + (E[q][t] + of[:, 0]) / 3600 / cc, c[q][1] + (N[q][t] + of[:, 1]) / 3600; x, y = m.w.all_world2pix(ra, de, 0); P.append((x, y)); J.append((ra, de))
            ok = np.all([(x > 40) & (x < I[0].sn.shape[1] - 40) & (y > 40) & (y < I[0].sn.shape[0] - 40) for x, y in P], 0); K = [Im(n, e, (m.seeing, [(x, y, mag) for x, y in zip(*p)] if False else [(x, y, mag) for x, y, o in zip(*p, ok) if o])) for (n, e), m, p in zip(EXP, I, P)]; u1, u2 = single(*K)[0], single(*K[::-1])[0]; f1 = [np.hypot((u['ra'] - r[:, None]) * cc, u['de'] - d_[:, None]).min(1) * 3600 < 1 for u, (r, d_) in zip((u1, u2), J)]
            pr = np.mean([any(np.hypot((u1['ra'][i] - J[0][0][q]) * cc, u1['de'][i] - J[0][1][q]) * 3600 < 1 and np.hypot((u2['ra'][j] - J[1][0][q]) * cc, u2['de'][j] - J[1][1][q]) * 3600 < 1 for i, j, _ in pairs(u1, u2, E, N, c, of[q])[0]) for q in np.where(ok)[0]]); print('injected', mag, 'n', ok.sum(), 'seen night 1, night 2', f1[0][ok].mean().round(2), f1[1][ok].mean().round(2), 'pair recovered', round(float(pr), 2), flush=True)
    rng = np.random.default_rng(1); ct = []
    H, W = I[0].sn.shape
    while len(ct) < 400:
        of = rng.uniform(-900, 900), rng.uniform(-300, 400)
        if np.hypot(*of) < 90: continue
        ok = True
        for q, m in enumerate(I):
            for se in (-1, 1):
                for sn_ in (-1, 1): x, y = m.w.all_world2pix(c[q][0] + (of[0] + se * 45) / 3600 / cc, c[q][1] + (of[1] + sn_ * 32) / 3600, 0); ok &= 5 < x < W - 5 and 5 < y < H - 5
        if ok: ct.append(len(pairs(s1, s2, E, N, c, of)[0]))
    ct = np.array(ct); print('shifted places with at least one pair:', (ct > 0).sum(), 'of', len(ct), 'pairs', ct.sum())
    if '--look' in sys.argv:
        pr, cnt = pairs(s1, s2, E, N, c); print('TARGET: one-night sources in the boxes', cnt, 'pairs', len(pr))
        for q, (s, b) in enumerate(((s1, c[0]), (s2, c[1]))):
            for i in range(len(s['ra'])):
                e, n = (s['ra'][i] - b[0]) * cc * 3600, (s['de'][i] - b[1]) * 3600; d = np.hypot(E[q] - e, N[q] - n).min()
                if d < 3: print('  night', q + 1, 'E,N', round(e, 1), round(n, 1), 'to nearest orbit', round(d, 1), 'S/N', round(s['sn'][i], 1), 'mag', round(s['mag'][i], 2), 'other night', round(s['other'][i], 1), 'ra dec', round(s['ra'][i], 6), round(s['de'][i], 6), 'xy', round(s['x'][i], 1), round(s['y'][i], 1))
        for i, j, r in pr: print('  PAIR', i, j, 'residual', round(r, 2), [(round(float(s['ra'][k]), 6), round(float(s['de'][k]), 6), round(float(s['sn'][k]), 1), round(float(s['mag'][k]), 2)) for s, k in ((s1, i), (s2, j))])


if __name__ == '__main__': main()
