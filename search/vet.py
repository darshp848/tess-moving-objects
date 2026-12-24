"""Pictures and numbers for one track: matched-filter stamps along the track, halves, odd/even bins, flux."""
import json, sys, numpy as np
from pathlib import Path
from . import geom, clean, prf
from .stack import Field
from .inject import VT, ZP
R = 12


def stamps(F, h, sign=1):
    T = F.tile_of(h)
    q = sign * T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; n = 2 * R + 1; N = np.zeros((len(F.t), n, n), 'f4'); D = np.zeros_like(N)
    from . import fast
    if fast.on('report'): return (q, *fast.stamps(F, q, R, len(F.t)))
    for k, (x, y) in enumerate(q):
        ix, iy = int(np.floor(x)), int(np.floor(y)); u, v = x - ix, y - iy
        a, b = max(0, ix - R), min(2048, ix + R + 2); c, d = max(0, iy - R), min(2048, iy + R + 2)
        if b - a < 2 or d - c < 2: continue
        for A, O, s in ((F.N, N, clean.UN), (F.D, D, clean.UD)):
            Z = np.zeros((n + 1, n + 1), 'f4'); Z[c - iy + R:d - iy + R, a - ix + R:b - ix + R] = A[k, c:d, a:b]
            O[k] = ((1 - v) * ((1 - u) * Z[:-1, :-1] + u * Z[:-1, 1:]) + v * ((1 - u) * Z[1:, :-1] + u * Z[1:, 1:])) / s
    return q, N, D


def comb(N, D, m): return N[m].sum(0) / np.sqrt(np.maximum(D[m].sum(0), .5))


def numbers(F, h, sign=1, sd=None):
    q, N, D = stamps(F, h, sign); k = np.arange(len(N)); al = np.ones(len(N), bool); S = comb(N, D, al)
    o = np.ones_like(S, bool); o[R - 4:R + 5, R - 4:R + 5] = False; sd = 1.4826 * np.median(abs(S[o] - np.median(S[o])))
    G = np.load(F.d / f'norm_{F.mode}.npy'); g = float(G[int(np.clip(h['y'], 0, 2047)) // 128, int(np.clip(h['x'], 0, 2047)) // 128])
    A = N[:, R, R].sum() / max(D[:, R, R].sum(), 1e-3) / np.sqrt(g); nz = N[:, R, R] / np.sqrt(np.maximum(D[:, R, R], .05))
    meta = F.meta; K = prf.kernel(prf.model(meta['sector'], meta['cam'], meta['ccd'], h['x'], h['y']), 3)
    from scipy.signal import correlate2d
    C = correlate2d(K, K); C = C / C.max(); C = C[3:10, 3:10]; P = S[R - 3:R + 4, R - 3:R + 4]
    shape = float((C * P).sum() / np.sqrt((C * C).sum() * max((P * P).sum(), 1e-9)))        # 1 = a point source
    top = np.sort(nz)[::-1]
    return dict(centre=float(S[R, R] / sd), local_rank=float((S[o] >= S[R, R]).sum()), odd=float(comb(N, D, k % 2 == 1)[R, R] / sd), even=float(comb(N, D, k % 2 == 0)[R, R] / sd),
                first=float(comb(N, D, k < len(k) // 2)[R, R] / sd), last=float(comb(N, D, k >= len(k) // 2)[R, R] / sd), shape=shape, flux=float(A),
                V=float(ZP + VT - 2.5 * np.log10(max(A, 1e-3))), top_bins=top[:5].round(1).tolist(), ), (q, N, D, S / sd)


def picture(F, h, path, sign=1, title=''):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    v, (q, N, D, S) = numbers(F, h, sign); k = np.arange(len(N)); f, ax = plt.subplots(2, 6, figsize=(15, 5.2)); n = len(k)
    ps = [('all', k >= 0), ('odd', k % 2 == 1), ('even', k % 2 == 0)] + [(f'part {i+1}/6', (k >= i * n // 6) & (k < (i + 1) * n // 6)) for i in range(6)]
    for a, (nm, m) in zip(ax.ravel(), ps):
        z = comb(N, D, m); a.imshow(z, origin='lower', vmin=-4, vmax=max(6, h['z'] if nm == 'all' else 6), cmap='gray'); a.set_title(f'{nm}  {z[R, R]:.1f}', fontsize=9); a.axis('off')
    ref = np.load(F.d / 'ref.npy', mmap_mode='r'); a = ax[1, 3]; xa, ya = np.clip(np.floor(q.min(0)).astype(int) - 15, 0, 2040); xb, yb = np.clip(np.ceil(q.max(0)).astype(int) + 15, 8, 2048)
    im = np.log10(np.maximum(ref[ya:yb, xa:xb] - np.percentile(ref[ya:yb, xa:xb], 2) + 5, 1)); a.imshow(im, origin='lower', extent=(xa, xb, ya, yb), cmap='gray_r'); a.plot(q[:, 0], q[:, 1], 'r-', lw=.7); a.set_title('path on star image', fontsize=9)
    a = ax[1, 4]; c = np.cumsum(N[:, R, R]) / np.sqrt(max(D[:, R, R].sum(), 1)); a.plot(F.t, c); a.set_title('running S/N', fontsize=9)
    a = ax[1, 5]; a.plot(F.t, N[:, R, R] / np.sqrt(np.maximum(D[:, R, R], .05)), '.', ms=2); a.set_title('S/N per bin', fontsize=9)
    Path(path).parent.mkdir(parents=True, exist_ok=True); f.suptitle(f"{title} z {h['z']:.1f}  x {h['x']:.1f} y {h['y']:.1f}  v {h['vx']:.2f},{h['vy']:.2f} px/d  V {v['V']:.1f}  shape {v['shape']:.2f}", fontsize=10); f.tight_layout(); f.savefig(path, dpi=60); plt.close(f); return v
