"""plant40.py KEY...: as plant.py, but within 40 arcsec of the place of the final orbit, added to the image before the source search; found again by the same code and rule. Star shape: median of real stars of the image."""
import sys, json, copy, resource, numpy as np, pa, srch
from scipy.ndimage import shift as sh
rng = np.random.default_rng(11); out = {}
def stamp(L, c):
    cat = L.cat; x, y = c.pix(cat['ra'], cat['dec']); mg = cat['mag_' + L.filt]; ok = (cat['type'] == 'PSF') & (mg > 17) & (mg < 20) & (x > 25) & (x < c.d.shape[1] - 26) & (y > 25) & (y < c.d.shape[0] - 26); S = []
    for i in np.where(ok)[0]:
        g = c.gfit(x[i], y[i]); r = np.hypot((cat['ra'] - cat['ra'][i]) * L.cd, cat['dec'] - cat['dec'][i]) * 3600
        if not g or ((r < 7) & (cat['mag_any'] < mg[i] + 3.5)).sum() != 1: continue
        jx, jy = int(round(g[0])), int(round(g[1])); t = c.d[jy - 14:jy + 15, jx - 14:jx + 15]
        if t.shape != (29, 29) or c.bad[jy - 14:jy + 15, jx - 14:jx + 15].any(): continue
        S.append(sh(t, (jy - g[1], jx - g[0]), order=3) / c.flux(g[0], g[1]))
    return np.median(S, 0), len(S)
for key in sys.argv[1:]:
    L = pa.Look(key, cloud=pa.D + 'final.npz', quiet=True); L.cov = np.eye(2) * 16.35**2; L.iv = np.linalg.inv(L.cov); c = max(L.C, key=lambda c: c.d.size); st, ns = stamp(L, c); m0 = pa.BASE[L.filt] + L.dm; Lc = np.linalg.cholesky(L.cov); res = {}
    for dm in (0.,):
        n = k = 0; why = {}
        for rnd in range(5):
            P = []; tries = 0
            while len(P) < 8 and tries < 400:
                tries += 1; u = rng.normal(size=2)
                if (u**2).sum() < pa.LIM and all(np.hypot(*(Lc @ u - z)) > 7 for z in P): P.append(Lc @ u)
            b = copy.copy(c); b.d = c.d.copy(); f = 10**(-.4 * (m0 + dm - c.zp)); put = []
            for q in P:
                x, y = map(float, c.pix(L.ra + q[0] / 3600 / L.cd + c.off[0] / 3600 / L.cd, L.dec + q[1] / 3600 + c.off[1] / 3600)); i, j = int(round(y)), int(round(x))
                if i < 15 or j < 15 or i > c.d.shape[0] - 16 or j > c.d.shape[1] - 16: continue
                t = sh(st, (y - i, x - j), order=3) * f; t = t + rng.normal(size=t.shape) * np.sqrt(np.maximum(t, 0) / 4.); b.d[i - 14:i + 15, j - 14:j + 15] += np.where(c.bad[i - 14:i + 15, j - 14:j + 15], 0, t); put.append(q)
            b.filter(); sr = [s for s in L.sources(b) if any(np.hypot(s['e'] - q[0], s['n'] - q[1]) < .8 for q in put)]
            for q in put:
                n += 1; h = [s for s in sr if np.hypot(s['e'] - q[0], s['n'] - q[1]) < .8]
                if not h: why['not found'] = why.get('not found', 0) + 1; continue
                s = L.judge(max(h, key=lambda s: s['sn'])); k += bool(s.get('strict')); [why.__setitem__(w, why.get(w, 0) + 1) for w in s['why']]
        res[round(m0 + dm, 2)] = (k, n); print(key, L.filt, '%.2f: %d of %d recovered' % (m0 + dm, k, n), why, 'star shape from', ns, 'stars, 5-sigma limit %.2f' % L.lim(c), 'peak memory %.0f MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)
    out[key] = {str(a): v for a, v in res.items()}; f = pa.D + 'plant40.json'
    try: old = json.load(open(f))
    except Exception: old = {}
    old.update(out); json.dump(old, open(f, 'w'), indent=1); del L, c, b
