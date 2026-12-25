"""Sum of the images of one night along a predicted motion. Every image: sky off, laid on one frame, minus the mean of the images taken more than GAP minutes apart
(fitted with small changes of place and width), pixels near stars given less weight, moved by the predicted motion, summed, matched filter. Planted stars go in before the subtraction.
i52_sum.py LIST.json NIGHT DIR OUT.json RADIUS_arcsec G_expected"""
import sys, os, json, glob, io, requests, warnings, numpy as np
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates, gaussian_filter, median_filter, binary_dilation, maximum_filter
warnings.filterwarnings('ignore'); lf, nt, DD, out, RAD, GX = sys.argv[1:7]; RAD, GX = float(RAD), float(GX); GAP = float(os.environ.get('GAP', 18)); rng = np.random.default_rng(7)
L = [o for o in json.load(open(lf)) if o['utc'].startswith(nt)]; r0, d0 = np.mean([o['ra'] for o in L]), np.mean([o['dec'] for o in L]); c0 = np.cos(np.radians(d0)); I = []
for o in L:
    h = fits.open(f"{DD}/{o['product'].split(':')[-1]}.fits")[0]; a = h.data.astype(float); bad = (a > 50000) | (a <= 0); b = median_filter(a[::4, ::4], 17, mode='nearest'); b = np.kron(b, np.ones((4, 4)))[:a.shape[0], :a.shape[1]]; b = np.pad(b, [(0, a.shape[0] - b.shape[0]), (0, a.shape[1] - b.shape[1])], mode='edge'); I.append(dict(a=a - gaussian_filter(b, 6), bad=bad, w=WCS(h.header), t=float(h.header['MJD']), fw=float(h.header['FWHM_MED']), o=o))
T = np.array([i['t'] for i in I]); W0 = I[len(I) // 2]['w']; n = min(min(i['a'].shape) for i in I); SC = np.sqrt(abs(np.linalg.det(W0.pixel_scale_matrix))) * 3600; yy, xx = np.mgrid[0:n, 0:n]; gy, gx = np.mgrid[0:n:30, 0:n:30]; print('images', len(I), 'pixel %.3f' % SC, 'size', n, 'fwhm px', np.round([i['fw'] for i in I], 2).tolist()); print('time in header minus list, s', np.round([(i['t'] - i['o']['mjd']) * 86400 for i in I][:3], 1))
A = []; B = []
for i in I:                                                                      # one frame
    ra, de = W0.all_pix2world(gx.ravel(), gy.ravel(), 0); x, y = i['w'].all_world2pix(ra, de, 0); M = np.c_[np.ones(gx.size), gx.ravel() / n, gy.ravel() / n, (gx.ravel() / n) ** 2, gx.ravel() * gy.ravel() / n ** 2, (gy.ravel() / n) ** 2]; F = np.stack([np.ones((n, n)), xx / n, yy / n, (xx / n) ** 2, xx * yy / n ** 2, (yy / n) ** 2], -1); X, Y = [F @ np.linalg.lstsq(M, q, rcond=None)[0] for q in (x, y)]
    A.append(map_coordinates(i['a'], [Y, X], order=3, cval=np.nan)); B.append(map_coordinates(i['bad'].astype(float), [Y, X], order=1, cval=1.) > .01)
A = np.array(A); B = np.array(B) | ~np.isfinite(A); A[B] = 0
z = requests.get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c={r0:.5f}{d0:+.5f}&-c.rm=11&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag&-out.max=90000&Gmag=%3C21', timeout=90).text; G = []
for l in z.splitlines():
    try: G.append([float(v) if v.strip() else 0. for v in l.split('\t')]); 
    except ValueError: pass
G = np.array([g for g in G if len(g) == 5]); yr = 6.01; sx, sy = W0.all_world2pix(G[:, 0] + G[:, 2] * yr / 3.6e6 / c0, G[:, 1] + G[:, 3] * yr / 3.6e6, 0); g = G[:, 4]; print('Gaia stars', len(G))
S0 = np.median(A, 0); iso = [k for k in range(len(g)) if 15 < g[k] < 18.5 and 15 < sx[k] < n - 16 and 15 < sy[k] < n - 16 and not ((np.hypot(sx - sx[k], sy - sy[k]) < 12) & (g < g[k] + 3) & (np.arange(len(g)) != k)).any()]; print('single stars', len(iso))
sg0 = np.median([i['fw'] for i in I]) / 2.355
def star(a, x, y, s=None):
    i, j = int(round(x)), int(round(y)); q = a[j - 9:j + 10, i - 9:i + 10]; v, u = np.mgrid[-9:10, -9:10]; r = np.hypot(u - x + i, v - y + j); return q, r, u - x + i, v - y + j
def width(a):
    r = []
    for k in iso[:80]: q, d, u, v = star(a, sx[k], sy[k]); m = d < 5; p = np.clip(q, 0, None) * np.exp(-d ** 2 / 2 / 2.2 ** 2) * m; cx, cy = (p * u).sum() / p.sum(), (p * v).sum() / p.sum(); s2 = (p * ((u - cx) ** 2 + (v - cy) ** 2)).sum() / p.sum() / 2; s2 = 1 / (1 / s2 - 1 / 2.2 ** 2) if s2 < 4.5 else np.nan; r.append((np.sqrt(s2), cx, cy))
    return np.nanmedian(r, 0)
WI = np.array([width(a) for a in A]); print('star sigma px', WI[:, 0].round(2).tolist()); print('offsets px max', abs(WI[:, 1:]).max(0).round(2)); fl = np.array([[(lambda q, d, u, v: q[d < 6].sum())(*star(a, sx[k], sy[k])) for k in iso] for a in A]); ref = np.median(fl, 0); sc = np.array([np.median(f / ref) for f in fl]); zp = float(np.median(g[iso] + 2.5 * np.log10(ref))); print('transparency', sc.round(2).tolist(), 'zero point G %.2f' % zp)
A /= sc[:, None, None]; sd = np.array([1.4826 * np.median(abs(a[~b][::31] - np.median(a[~b][::31]))) for a, b in zip(A, B)]); print('sky sd', sd.round(1).tolist())
px, py = W0.all_world2pix([o['ra'] for o in L], [o['dec'] for o in L], 0); mx, my = px - px.mean(), py - py.mean(); print('motion px', (px[-1] - px[0]).round(2), (py[-1] - py[0]).round(2))
hot = np.zeros((n, n), bool)
for k in range(len(g)):
    if g[k] < 19: r = 3 + 2.2 * max(0, 17 - g[k]); hot |= np.hypot(xx - sx[k], yy - sy[k]) < min(r, 40)
def psfadd(a, x, y, f, s, be=3.5):
    i, j = int(round(x)), int(round(y)); v, u = np.mgrid[-10:11, -10:11]; al = s * 2.355 / 2 / np.sqrt(2 ** (1 / be) - 1); q = (1 + ((u - x + i) ** 2 + (v - y + j) ** 2) / al ** 2) ** -be; a[j - 10:j + 11, i - 10:i + 11] += f * q / q.sum()
def run(plant=(), sign=1, sub=None):
    Q = A
    if len(plant):
        Q = A.copy()
        for k in range(len(Q)):
            for x, y, m in plant: psfadd(Q[k], x + mx[k], y + my[k], 10 ** (-.4 * (m - zp)), WI[k, 0])
    N = np.zeros((n, n)); D = np.zeros((n, n))
    for k in (range(len(Q)) if sub is None else sub):
        far = abs(T - T[k]) * 1440 > GAP; w = (1 / sd[far] ** 2)[:, None, None] * ~B[far]; S = (Q[far] * w).sum(0) / np.maximum(w.sum(0), 1e-9); s1 = gaussian_filter(S, .8); s2 = gaussian_filter(S, 1.6); dy, dx = np.gradient(s1); P = [S, s1 - S, s2 - S, dx, dy, np.ones_like(S)]; m = (S > 6 * sd[k] / 3) & (S < 9000) & ~B[k]; m |= (rng.random((n, n)) < .03) & ~B[k]; e = np.sqrt(sd[k] ** 2 + np.clip(S, 0, None) / 2.6 + (.04 * S) ** 2); X = np.stack([p[m] / e[m] for p in P], 1); y = Q[k][m] / e[m]
        for _ in range(2): c = np.linalg.lstsq(X, y, rcond=None)[0]; r = y - X @ c; u = abs(r) < 4; X, y = X[u], y[u]
        d = Q[k] - sum(a * p for a, p in zip(c, P)); d -= np.median(d[~hot & ~B[k]]); v = sd[k] ** 2 + np.clip(S, 0, None) / 2.6 + (.05 * S) ** 2; ok = ~B[k] & ~(hot & (S > 4000)) & (abs(d) < 5 * np.sqrt(v)); iv = ok / v
        sh = [sign * -1 * my[k] * -1, sign * mx[k]]; co = [yy + sh[0], xx + sh[1]]; N += map_coordinates(d * iv, co, order=1); D += map_coordinates(iv, co, order=1)
    s = np.median(WI[:, 0]); K = gaussian_filter(N, s); H = gaussian_filter(D, s); f = K / np.maximum(H, 1e-9) * 4 * np.pi * s ** 2; e = np.sqrt(4 * np.pi) * s / np.sqrt(np.maximum(H, 1e-9)); z = np.where(H > .3 * np.median(H), f / e, np.nan); g_ = z[40:-40, 40:-40]; g_ = g_[np.isfinite(g_)][::11]; q = 1.4826 * np.median(abs(g_ - np.median(g_))); return (z - np.median(g_)) / q, f, e * q
def peaks(z, x, y, rad, snm): i0, j0 = int(x), int(y); h = int(rad / SC) + 2; q = np.nan_to_num(z[j0 - h:j0 + h + 1, i0 - h:i0 + h + 1], nan=-9); v, u = np.indices(q.shape); d = np.hypot(u + i0 - h - x, v + j0 - h - y) * SC; pk = (q == maximum_filter(q, 5)) & (d <= rad) & (q >= snm); return sorted([(float(q[a, b]), float(b + i0 - h), float(a + j0 - h)) for a, b in np.argwhere(pk)], reverse=True)
if __name__ == '__main__':
    x0, y0 = px.mean(), py.mean(); h1, h2 = np.arange(len(T) // 2), np.arange(len(T) // 2, len(T)); Z, F, E = run(); Z1, Z2 = run(sub=h1)[0], run(sub=h2)[0]; ZR = run(sign=-1)[0]
    def tests(z, z1, z2, f, x, y, rad):
        for s, a, b in peaks(z, x, y, rad, 5.):
            v = [max([p[0] for p in peaks(q, a, b, 1.6 * 1.0, -9)] + [float(q[int(round(b)), int(round(a))])]) for q in (z1, z2)]; m = zp - 2.5 * np.log10(max(f[int(b), int(a)], 1e-9))
            if min(v) >= 3 and abs(m - GX) <= 1: return s, a, b, v, m
        return None
    lim = zp - 2.5 * np.log10(5 * np.nanmedian(E)); print('depth of the sum, S/N 5: G %.2f' % lim, ' star of G %.1f gives S/N %.1f' % (GX, 5 * 10 ** (-.4 * (GX - lim)))); P = peaks(Z, x0, y0, RAD, 3.); R = dict(depth5=round(float(lim), 2), centre=[float(x0), float(y0)], peaks=[])
    for s, a, b in P[:6]:
        ra, de = W0.all_pix2world(a, b, 0); q = dict(sn=round(s, 2), ra=round(float(ra), 6), dec=round(float(de), 6), off=round(float(np.hypot(a - x0, b - y0) * SC), 2), halves=[round(max(p[0] for p in peaks(q_, a, b, 1.6, -9) or [(-9,)]), 2) for q_ in (Z1, Z2)], G=round(float(zp - 2.5 * np.log10(max(F[int(b), int(a)], 1e-9))), 2), reversed_sum=round(float(np.nanmax(ZR[int(b) - 1:int(b) + 2, int(a) - 1:int(a) + 2])), 2), star=round(float(np.nanmin(np.hypot(sx - a, sy - b)) * SC), 1)); R['peaks'].append(q); print(q)
    R['pass'] = tests(Z, Z1, Z2, F, x0, y0, RAD); print('PASS' if R['pass'] else 'no pass', R['pass']); h = RAD / SC; cs = [(x, y) for x in np.arange(45, n - 45, 2 * h / 1.0) for y in np.arange(45, n - 45, 2 * h) if np.hypot(x - x0, y - y0) > 3 * h]; t = [tests(Z, Z1, Z2, F, x, y, RAD) for x, y in cs]; mxs = [max([p[0] for p in peaks(Z, x, y, RAD, 0)] + [0]) for x, y in cs]; R['moved'] = [sum(v is not None for v in t), len(cs)]; R['moved_max'] = np.percentile(mxs, [50, 95, 99, 100]).round(2).tolist(); print('moved regions passing', R['moved'], 'highest peaks 50 95 99 100%', R['moved_max']); tr = [tests(ZR, ZR * 0 + 9, ZR * 0 + 9, F, x, y, RAD) for x, y in cs]; print('peaks of 5 along the reversed motion', sum(v is not None for v in tr))
    np.savez_compressed(out.replace('.json', '.npz'), Z=Z.astype('f4'), Z1=Z1.astype('f4'), Z2=Z2.astype('f4')); R['planted'] = {}
    for m in (GX, GX + .4):
        ok = sn = 0; tot = 0; sv = []
        for rr in range(3):
            pl = []
            while len(pl) < 25:
                x, y = rng.uniform(50, n - 50, 2)
                if np.hypot(x - x0, y - y0) > 2 * h and all(np.hypot(x - a, y - b) > 30 for a, b, _ in pl): pl.append((x, y, m))
            z, f, e = run(pl); z1, z2 = run(pl, sub=h1)[0], run(pl, sub=h2)[0]
            for x, y, _ in pl: tot += 1; v = tests(z, z1, z2, f, x, y, 3.); ok += v is not None; sv.append(max([p[0] for p in peaks(z, x, y, 3., 0)] + [0]))
        R['planted'][str(round(m, 2))] = [ok, tot, float(np.median(sv))]; print('planted G %.1f: pass %d of %d, median S/N %.1f' % (m, ok, tot, np.median(sv)), flush=True)
    json.dump(R, open(out, 'w'), indent=1, default=float)
