"""Star subtraction and matched filter for one binned cube.

Each pixel light curve is fitted, with time weights, by a common basis: constant, slow splines and the
principal components of the surrounding block. Output per bin: N (matched-filter numerator) and D
(its variance), quantised to int8/uint8 so that N/sqrt(D) summed along a track is a S/N.
"""
import json, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.interpolate import BSpline
from . import prf
from .clib import corr, crms
UN, UD = 10., 24.
CFG = dict(fast=dict(hours=1, npc=32, knot=2.0, clip=5., red=6), slow=dict(hours=3, npc=16, knot=9.0, clip=5., red=8))
BLK = 128


def splines(t, knot):
    k = max(1, int(round((t[-1] - t[0]) / knot))); q = np.linspace(t[0], t[-1], k + 1)
    q = np.r_[[q[0]] * 3, q, [q[-1]] * 3]; q[-4:] += 1e-6
    return BSpline.design_matrix(t, q, 3).toarray()


mad = crms


def block(X, t, cfg, tn):
    """X (T, P) -> residual, per-pixel sigma, per-time scale."""
    T, P = X.shape; s = (np.maximum(tn, 1e-3) / np.median(tn)).astype('f4'); X = X - np.median(X[::3], 0)
    for it in range(2):
        w = 1 / s; S = splines(t, cfg['knot']).astype('f4') * w[:, None]
        Q = np.linalg.qr(S)[0]
        Y = X * w[:, None]
        Z = Y - Q @ (Q.T @ Y)
        sg = np.maximum(mad(Z[:, :], 0), 1e-3)
        Z = np.clip(Z / sg, -4, 4)
        if cfg['npc']:
            C = Z @ Z.T; ev, U = np.linalg.eigh(C); U = U[:, -cfg['npc']:]
            Q = np.linalg.qr(np.c_[Q, U])[0]
        Z = Y - Q @ (Q.T @ Y)
        # one clipped refit so that outliers (asteroids, bright movers) do not leave troughs
        sg = np.maximum(mad(Z, 0), 1e-3); lim = 3.5 * sg; Z2 = np.clip(Z, -lim, lim); Y2 = Y - Z + Z2
        Z = Y - Q @ (Q.T @ Y2)
        sg = np.maximum(mad(Z, 0), 1e-3)
        # A component can lock on to one bin and leave no residual there. Correct the scale for the
        # leverage h, never let a bin look better than 0.6 of the median, and drop bins with h > 0.5.
        h = (Q * Q).sum(1); f = np.maximum(mad(Z / sg, 1), 1e-2) / np.sqrt(np.maximum(1 - h, .05))
        if it == 0: s = s * f; s = np.maximum(s / np.median(s), .6).astype('f4')
    s = s * f; s = np.maximum(s, .6 * np.median(s)); s[h > .5] = 1e3
    return Z / w[:, None], sg, s


def asteroids(meta):
    from .known import load_known
    K = load_known(meta['sector'], meta['cam'], meta['ccd'])
    return [(o['V'], np.array(o['track'], float)) for o in K if o['V'] < float(__import__('os').environ.get('TESS_MASK_V', '19')) and o['rate_px_day'] > 20 and len(o.get('track', [])) > 1]


def movers(meta, t, hours, ya, H, W, grow=4.):
    """Pixels and bins covered by known fast movers (V < 19, over 20 px/day), as a mask (T, H, W). Bright ones (V < 14) have wide wings and comae: 4 times the radius."""
    M = np.zeros((len(t), H, W), bool); ns = max(1, int(hours)); sub = ((np.arange(ns) + .5) / ns - .5) * hours / 24
    for V, tr, dt in [(*o, q) for o in asteroids(meta) for q in sub]:
        x, y = np.interp(t + dt, tr[:, 0], tr[:, 1], np.nan, np.nan), np.interp(t + dt, tr[:, 0], tr[:, 2], np.nan, np.nan)
        rad = 12 if V < 10 else 8 if V < 13 else 5 if V < 15 else 3.6 if V < 17 else 2.6; rad = rad * grow if V < 14 else rad; m = int(rad)
        for k in np.where(np.isfinite(x) & (y > ya - rad) & (y < ya + H + rad))[0]:
            cx, cy = int(round(x[k])), int(round(y[k])); a, b = max(cx - m, 0), min(cx + m + 1, W); c, e = max(cy - m - ya, 0), min(cy + m + 1 - ya, H)
            if a < b and c < e:
                yy, xx = np.ogrid[c:e, a:b]; M[k, c:e, a:b] |= (xx - x[k])**2 + (yy + ya - y[k])**2 <= rad * rad
    return M


def fill(F, M, t):
    """Replace masked values by a straight line in time between the nearest unmasked bins of the same pixel."""
    for y, x in zip(*np.where(M.any(0))):
        m = M[:, y, x]
        if m.mean() < .5: F[m, y, x] = np.interp(t[m], t[~m], F[~m, y, x])


def work(a):
    d, y0, mode, tag, bins, srcn = a; tag = tag or ''
    d = Path(d); cfg = CFG[mode]; meta = json.load(open(d / 'meta.json'))
    t0 = np.array([b['btjd'] for b in meta['bins']]); idx = np.array([b['bin'] for b in meta['bins']])
    tn = np.array([b['noise'] for b in meta['bins']]); cube = np.load(d / srcn, mmap_mode='r'); half = 3
    ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4)
    C = np.array(cube[:, ya:yb]).astype('f4')[idx]
    F = np.stack([C[g].mean(0) if len(g) > 1 else C[g[0]] for g in bins]); del C
    t = np.array([t0[g].mean() for g in bins]); nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins])
    M = movers(meta, t, cfg['hours'], ya, *F.shape[1:], cfg.get('grow', 4.))
    if cfg.get('premask', 1): fill(F, M, t)         # before the fit, so that the components do not learn the mover
    T, H, W = F.shape; R = np.empty_like(F); IV = np.empty_like(F)
    for x0 in range(0, W, BLK):
        X = F[:, :, x0:x0 + BLK]; r, sg, s = block(X.reshape(T, -1), t, cfg, nz); shp = X.shape[1:]
        # floor on pixel noise: 60% of the block's 20th percentile
        sg = np.maximum(sg, .6 * np.percentile(sg, 20)).reshape(shp); r = r.reshape(X.shape)
        r = np.clip(r / (sg[None] * s[:, None, None]), -cfg['clip'], cfg['clip'])
        # pixels whose residuals stay correlated in time (variable or saturated stars) get less weight
        G = T // cfg['red']; q = r[:G * cfg['red']].reshape(G, cfg['red'], *shp).mean(1)
        if mode == 'slow':       # a bright slow object stays about a day on a pixel and must not count as a bad star: use medians
            rho = np.maximum(1, cfg['red'] * np.median(q * q, 0) / .455 / np.maximum(np.median(r * r, 0) / .455, .05) / 1.6)
        else: rho = np.maximum(1, cfg['red'] * (q * q).mean(0) / np.maximum((r * r).mean(0), .05) / 1.2)
        r /= np.sqrt(rho); sd = sg[None] * s[:, None, None] * np.sqrt(rho)
        R[:, :, x0:x0 + BLK] = r / sd; IV[:, :, x0:x0 + BLK] = 1 / sd**2
    del F
    R[M] = 0; IV[M] = 0
    N = np.lib.format.open_memmap(d / f'N_{mode}{tag}.npy', mode='r+'); D = np.lib.format.open_memmap(d / f'D_{mode}{tag}.npy', mode='r+')
    norm = np.lib.format.open_memmap(d / f'norm_{mode}{tag}.npy', mode='r+')
    sec, cam, ccd = meta['sector'], meta['cam'], meta['ccd']; cy = min(BLK, 2048 - y0)
    for x0 in range(0, W, BLK):
        K = prf.kernel(prf.model(sec, cam, ccd, x0 + BLK / 2, y0 + BLK / 2), half).astype('f4')
        xa, xb = max(0, x0 - 4), min(W, x0 + BLK + 4)
        n = corr(R[:, :, xa:xb], K)
        v = corr(IV[:, :, xa:xb], K * K)
        n = n[:, y0 - ya:y0 - ya + cy, x0 - xa:x0 - xa + BLK]; v = v[:, y0 - ya:y0 - ya + cy, x0 - xa:x0 - xa + BLK]
        # bins whose filtered residuals have wide tails in this block (scattered light, pointing) are dropped
        bad = (np.abs(n[:, ::2, ::2]) > 4 * np.sqrt(np.maximum(v[:, ::2, ::2], 1e-9))).mean((1, 2))
        bad = bad > max(.01, 3 * np.median(bad) + .005)          # relative: a bright variable star gives tails in every bin
        if bad.mean() > .25: bad[:] = False
        n[bad] = 0; v[bad] = 0; g = max(float(np.median(v[~bad])), 1e-6); norm[y0 // BLK, x0 // BLK] = g
        N[:, y0:y0 + cy, x0:x0 + BLK] = np.rint(np.clip(n / np.sqrt(g) * UN, -127, 127)).astype('i1')
        D[:, y0:y0 + cy, x0:x0 + BLK] = np.rint(np.clip(v / g * UD, 0, 127)).astype('i1')
    return y0


def groups(meta, hours):
    t = np.array([b['btjd'] for b in meta['bins']])
    g = np.floor((t - t[0]) * 24 / hours + .02).astype(int) if hours > meta['hours'] else np.arange(len(t))
    return [np.where(g == k)[0] for k in np.unique(g)]


def run(d, mode='fast', src='cube.npy', procs=4, tag=''):
    d = Path(d); meta = json.load(open(d / 'meta.json')); bins = groups(meta, CFG[mode]['hours']); T = len(bins)
    t0 = time.time()
    for n, s in ((f'N_{mode}{tag}.npy', (T, 2048, 2048)), (f'D_{mode}{tag}.npy', (T, 2048, 2048))):
        np.lib.format.open_memmap(d / n, mode='w+', dtype='i1', shape=s)
    np.lib.format.open_memmap(d / f'norm_{mode}{tag}.npy', mode='w+', dtype='f4', shape=(16, 16))
    prf.raw(meta['sector'], meta['cam'], meta['ccd']); print('known asteroids masked:', len(asteroids(meta)), flush=True)
    jobs = [(str(d), y, mode, tag, bins, src) for y in range(0, 2048, BLK)]
    with ProcessPoolExecutor(procs) as p:
        for k, y in enumerate(p.map(work, jobs)): print(f'clean {mode} row {y} {time.time()-t0:.0f}s', flush=True)
    b = meta['bins']; t = [float(np.mean([b[i]['btjd'] for i in g])) for g in bins]
    json.dump(t, open(d / f't_{mode}.json', 'w'))


if __name__ == '__main__': run(sys.argv[1], *sys.argv[2:4])
