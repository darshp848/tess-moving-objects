"""Star subtraction of a strip of one chip.  Same algorithm as search/clean.py (block() is called unchanged) with two
differences: only columns X0..X1 are worked on, and catalogued asteroids are masked to V 21.5 (not 19) with wider radii."""
import json, time, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from search import clean as C, prf
from search.known import load_known
from search.clib import corr
from .load import strip
BLK = C.BLK; MASKV = 21.5
RAD = ((11, 27), (13, 17), (15, 9), (17, 5), (19, 3.2), (MASKV, 2.2))        # V limit, radius in px before the matched filter


def asteroids(m): return [(o['V'], np.array(o['track'], float)) for o in load_known(m['sector'], m['cam'], m['ccd']) if o['V'] < MASKV and o['rate_px_day'] > 20 and len(o.get('track', [])) > 1]


def work(a):
    d, y0, tag, src = a; d = Path(d); cfg = C.CFG['fast']; meta = json.load(open(d / 'meta.json')); X0, X1 = meta['strip']
    bins = C.groups(meta, 1); t = np.array([b['btjd'] for b in meta['bins']]); idx = np.array([b['bin'] for b in meta['bins']]); nz = np.array([b['noise'] for b in meta['bins']])
    ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4); F = np.array(strip(d / src, X0, X1)[:, ya:yb]).astype('f4')[idx]
    T, H, W = F.shape; R = np.empty_like(F); IV = np.empty_like(F)
    for x0 in range(0, W, BLK):
        X = F[:, :, x0:x0 + BLK]; r, sg, s = C.block(X.reshape(T, -1), t, cfg, nz); shp = X.shape[1:]
        sg = np.maximum(sg, .6 * np.percentile(sg, 20)).reshape(shp); r = np.clip(r.reshape(X.shape) / (sg[None] * s[:, None, None]), -cfg['clip'], cfg['clip'])
        G = T // cfg['red']; q = r[:G * cfg['red']].reshape(G, cfg['red'], *shp).mean(1); rho = np.maximum(1, cfg['red'] * (q * q).mean(0) / np.maximum((r * r).mean(0), .05) / 1.2)
        r /= np.sqrt(rho); sd = sg[None] * s[:, None, None] * np.sqrt(rho); R[:, :, x0:x0 + BLK] = r / sd; IV[:, :, x0:x0 + BLK] = 1 / sd**2
    del F
    for V, tr in asteroids(meta):
        x, y = [np.interp(t, tr[:, 0], tr[:, k], np.nan, np.nan) for k in (1, 2)]; x = x - X0; rad = next(r for v, r in RAD if V < v); m = int(np.ceil(rad))
        for k in np.where(np.isfinite(x) & (y > ya - rad) & (y < yb + rad) & (x > -rad) & (x < W + rad))[0]:
            cx, cy = int(round(x[k])), int(round(y[k])); a, b = max(cx - m, 0), min(cx + m + 1, W); c, e = max(cy - m - ya, 0), min(cy + m + 1 - ya, H)
            if a < b and c < e:
                yy, xx = np.ogrid[c:e, a:b]; z = (xx - x[k])**2 + (yy + ya - y[k])**2 <= rad * rad; R[k, c:e, a:b][z] = 0; IV[k, c:e, a:b][z] = 0
    N = np.lib.format.open_memmap(d / f'n{tag}.npy', mode='r+'); D = np.lib.format.open_memmap(d / f'd{tag}.npy', mode='r+'); sec, cam, ccd = meta['sector'], meta['cam'], meta['ccd']
    for x0 in range(0, W, BLK):
        K = prf.kernel(prf.model(sec, cam, ccd, X0 + x0 + BLK / 2, y0 + BLK / 2), 3).astype('f4'); xa, xb = max(0, x0 - 4), min(W, x0 + BLK + 4)
        n = corr(R[:, :, xa:xb], K)[:, y0 - ya:y0 - ya + BLK, x0 - xa:x0 - xa + BLK]; v = corr(IV[:, :, xa:xb], K * K)[:, y0 - ya:y0 - ya + BLK, x0 - xa:x0 - xa + BLK]
        bad = (np.abs(n[:, ::2, ::2]) > 4 * np.sqrt(np.maximum(v[:, ::2, ::2], 1e-9))).mean((1, 2)); bad = bad > max(.01, 3 * np.median(bad) + .005)
        if bad.mean() > .25: bad[:] = False
        n[bad] = 0; v[bad] = 0
        # physical units (e/s weighting) are kept here: the joined cube needs one scale for both chips
        N[:, y0:y0 + BLK, x0:x0 + BLK] = n; D[:, y0:y0 + BLK, x0:x0 + BLK] = v
    return y0


def run(d, src='cube.npy', tag='', procs=4):
    d = Path(d); meta = json.load(open(d / 'meta.json')); T = len(meta['bins']); t0 = time.time(); W = meta['strip'][1] - meta['strip'][0]
    for q in 'nd': np.lib.format.open_memmap(d / f'{q}{tag}.npy', mode='w+', dtype='f2', shape=(T, 2048, W))
    prf.raw(meta['sector'], meta['cam'], meta['ccd']); print('asteroids masked', len(asteroids(meta)), flush=True)
    with ProcessPoolExecutor(procs) as p: list(p.map(work, [(str(d), y, tag, src) for y in range(0, 2048, BLK)]))
    print(f'cleaned {d.name}{tag} {time.time()-t0:.0f}s', flush=True)
