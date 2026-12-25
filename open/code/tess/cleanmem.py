"""The survey's clean.work (search/clean.py) with the same arithmetic and a quarter of the memory, only columns lo to hi. Made from it by text changes."""
from search.clean import *
from search.clean import BLK, UN, UD


def work(a):
    d, y0, mode, tag, bins, srcn, lo, hi = a; tag = tag or ''
    d = Path(d); cfg = CFG[mode]; meta = json.load(open(d / 'meta.json'))
    t0 = np.array([b['btjd'] for b in meta['bins']]); idx = np.array([b['bin'] for b in meta['bins']])
    tn = np.array([b['noise'] for b in meta['bins']]); cube = np.load(d / srcn, mmap_mode='r'); half = 3
    ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4)
    F = np.stack([cube[idx[g], ya:yb, lo:hi].astype('f4').mean(0) for g in bins])
    t = np.array([t0[g].mean() for g in bins]); nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins])
    T, H, W = F.shape; R = F; IM = np.zeros((H, W), 'f4'); IS = np.zeros((T, W), 'f4'); cut = np.zeros(F.shape, bool)      # weights kept as pixel map x bin factor: 1/4 of the memory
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
        R[:, :, x0:x0 + BLK] = r / sd; IM[:, x0:x0 + BLK] = 1 / (sg * np.sqrt(rho))**2; IS[:, x0:x0 + BLK] = (1 / s**2)[:, None]
    # known fast asteroids (V < 19, over 20 px/day) are cut out of the residuals
    ns = max(1, int(cfg['hours'])); sub = ((np.arange(ns) + .5) / ns - .5) * cfg['hours'] / 24
    for V, tr, dt in [(*o, q) for o in asteroids(meta) for q in sub]:
        x, y = np.interp(t + dt, tr[:, 0], tr[:, 1], np.nan, np.nan) - lo, np.interp(t + dt, tr[:, 0], tr[:, 2], np.nan, np.nan)
        rad = 12 if V < 10 else 8 if V < 13 else 5 if V < 15 else 3.6 if V < 17 else 2.6; m = int(rad)
        for k in np.where(np.isfinite(x) & (y > ya - rad) & (y < yb + rad))[0]:
            cx, cy = int(round(x[k])), int(round(y[k])); a, b = max(cx - m, 0), min(cx + m + 1, W); c, e = max(cy - m - ya, 0), min(cy + m + 1 - ya, H)
            if a < b and c < e:
                yy, xx = np.ogrid[c:e, a:b]; z = (xx - x[k])**2 + (yy + ya - y[k])**2 <= rad * rad; R[k, c:e, a:b][z] = 0; cut[k, c:e, a:b][z] = True
    N = np.lib.format.open_memmap(d / f'N_{mode}{tag}.npy', mode='r+'); D = np.lib.format.open_memmap(d / f'D_{mode}{tag}.npy', mode='r+')
    norm = np.lib.format.open_memmap(d / f'norm_{mode}{tag}.npy', mode='r+')
    sec, cam, ccd = meta['sector'], meta['cam'], meta['ccd']; cy = min(BLK, 2048 - y0)
    for x0 in range(0, W, BLK):
        K = prf.kernel(prf.model(sec, cam, ccd, lo + x0 + BLK / 2, y0 + BLK / 2), half).astype('f4')
        xa, xb = max(0, x0 - 4), min(W, x0 + BLK + 4)
        n = corr(R[:, :, xa:xb], K)
        iv = IM[None, :, xa:xb] * IS[:, None, xa:xb]; iv[cut[:, :, xa:xb]] = 0; v = corr(iv, K * K); del iv
        n = n[:, y0 - ya:y0 - ya + cy, x0 - xa:x0 - xa + BLK]; v = v[:, y0 - ya:y0 - ya + cy, x0 - xa:x0 - xa + BLK]
        # bins whose filtered residuals have wide tails in this block (scattered light, pointing) are dropped
        bad = (np.abs(n[:, ::2, ::2]) > 4 * np.sqrt(np.maximum(v[:, ::2, ::2], 1e-9))).mean((1, 2))
        bad = bad > max(.01, 3 * np.median(bad) + .005)          # relative: a bright variable star gives tails in every bin
        if bad.mean() > .25: bad[:] = False
        n[bad] = 0; v[bad] = 0; g = max(float(np.median(v[~bad])), 1e-6); norm[y0 // BLK, (lo + x0) // BLK] = g
        N[:, y0:y0 + cy, lo + x0:lo + x0 + BLK] = np.rint(np.clip(n / np.sqrt(g) * UN, -127, 127)).astype('i1')
        D[:, y0:y0 + cy, lo + x0:lo + x0 + BLK] = np.rint(np.clip(v / g * UD, 0, 127)).astype('i1')
    return y0


