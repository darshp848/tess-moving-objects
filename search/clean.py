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
CFG = dict(fast=dict(hours=1, npc=16, knot=2.0, clip=5.), slow=dict(hours=3, npc=16, knot=9.0, clip=5.))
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


def work(a):
    d, y0, mode, keep, bins, srcn = a
    d = Path(d); cfg = CFG[mode]; meta = json.load(open(d / 'meta.json'))
    t0 = np.array([b['btjd'] for b in meta['bins']]); idx = np.array([b['bin'] for b in meta['bins']])
    tn = np.array([b['noise'] for b in meta['bins']]); cube = np.load(d / srcn, mmap_mode='r'); half = 3
    ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4)
    C = np.array(cube[:, ya:yb]).astype('f4')[idx]
    F = np.stack([C[g].mean(0) if len(g) > 1 else C[g[0]] for g in bins]); del C
    t = np.array([t0[g].mean() for g in bins]); nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins])
    T, H, W = F.shape; R = np.empty_like(F); IV = np.empty_like(F)
    for x0 in range(0, W, BLK):
        X = F[:, :, x0:x0 + BLK]; r, sg, s = block(X.reshape(T, -1), t, cfg, nz); shp = X.shape[1:]
        # floor on pixel noise: 60% of the block's 20th percentile
        sg = np.maximum(sg, .6 * np.percentile(sg, 20)).reshape(shp); r = r.reshape(X.shape)
        sd = sg[None] * s[:, None, None]
        r = np.clip(r / sd, -cfg['clip'], cfg['clip'])
        R[:, :, x0:x0 + BLK] = r / sd; IV[:, :, x0:x0 + BLK] = 1 / sd**2
    del F
    N = np.lib.format.open_memmap(d / f'N_{mode}.npy', mode='r+'); D = np.lib.format.open_memmap(d / f'D_{mode}.npy', mode='r+')
    norm = np.lib.format.open_memmap(d / f'norm_{mode}.npy', mode='r+')
    sec, cam, ccd = meta['sector'], meta['cam'], meta['ccd']; cy = min(BLK, 2048 - y0)
    for x0 in range(0, W, BLK):
        K = prf.kernel(prf.model(sec, cam, ccd, x0 + BLK / 2, y0 + BLK / 2), half).astype('f4')
        xa, xb = max(0, x0 - 4), min(W, x0 + BLK + 4)
        n = corr(R[:, :, xa:xb], K)
        v = corr(IV[:, :, xa:xb], K * K)
        n = n[:, y0 - ya:y0 - ya + cy, x0 - xa:x0 - xa + BLK]; v = v[:, y0 - ya:y0 - ya + cy, x0 - xa:x0 - xa + BLK]
        g = float(np.median(v)); norm[y0 // BLK, x0 // BLK] = g
        N[:, y0:y0 + cy, x0:x0 + BLK] = np.rint(np.clip(n / np.sqrt(g) * UN, -127, 127)).astype('i1')
        D[:, y0:y0 + cy, x0:x0 + BLK] = np.rint(np.clip(v / g * UD, 0, 127)).astype('i1')
    return y0


def groups(meta, hours):
    t = np.array([b['btjd'] for b in meta['bins']])
    g = np.floor((t - t[0]) * 24 / hours + .02).astype(int) if hours > meta['hours'] else np.arange(len(t))
    return [np.where(g == k)[0] for k in np.unique(g)]


def run(d, mode='fast', src='cube.npy', procs=4):
    d = Path(d); meta = json.load(open(d / 'meta.json')); bins = groups(meta, CFG[mode]['hours']); T = len(bins)
    t0 = time.time()
    for n, s in ((f'N_{mode}.npy', (T, 2048, 2048)), (f'D_{mode}.npy', (T, 2048, 2048))):
        np.lib.format.open_memmap(d / n, mode='w+', dtype='i1', shape=s)
    np.lib.format.open_memmap(d / f'norm_{mode}.npy', mode='w+', dtype='f4', shape=(16, 16))
    prf.raw(meta['sector'], meta['cam'], meta['ccd'])
    jobs = [(str(d), y, mode, None, bins, src) for y in range(0, 2048, BLK)]
    with ProcessPoolExecutor(procs) as p:
        for k, y in enumerate(p.map(work, jobs)): print(f'clean {mode} row {y} {time.time()-t0:.0f}s', flush=True)
    b = meta['bins']; t = [float(np.mean([b[i]['btjd'] for i in g])) for g in bins]
    json.dump(t, open(d / f't_{mode}.json', 'w'))


if __name__ == '__main__': run(sys.argv[1], *sys.argv[2:4])
