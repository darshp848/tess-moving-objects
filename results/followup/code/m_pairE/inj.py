"""inj.py NAME [known list json]: artificial stars inside the region (drawn from the ellipse), found again by the same code; sources judged on other nights only; known asteroids."""
import sys, json, numpy as np; import look, srch
from look import *
from scipy.ndimage import shift as sh
def star(c):
    x, y = c.pix(cat['ra'], cat['dec']); mg = cat[mb]; ok = (cat['type'] == 'PSF') & (mg > 17) & (mg < 19.5) & (x > 25) & (x < c.a.shape[1] - 26) & (y > 25) & (y < c.a.shape[0] - 26); S = []
    for i in np.where(ok)[0]:
        g = c.gfit(x[i], y[i]); r = np.hypot((cat['ra'] - cat['ra'][i]) * cd, cat['dec'] - cat['dec'][i]) * 3600
        if not g or ((r < 7) & (cat['mag_any'] < mg[i] + 3.5)).sum() != 1: continue
        jx, jy = int(round(g[0])), int(round(g[1])); t = c.d[jy - 14:jy + 15, jx - 14:jx + 15]
        if t.shape != (29, 29) or c.bad[jy - 14:jy + 15, jx - 14:jx + 15].any(): continue
        t = sh(t, (jy - g[1], jx - g[0]), order=3); S.append(t / c.flux(g[0], g[1]))
    S = np.array(S); m = np.median(S, 0); return m, len(S)                     # scaled so that the matched-filter flux of the stamp is 1
print('--- sources in the region judged by other nights only (catalog ignored)')
A = [judge(s) for c in C for s in sources(c)]
for s in sorted([s for s in A if chi(s['e'], s['n']) < LIM], key=lambda s: chi(s['e'], s['n'])):
    v = others_at(s); same = [q for q in v if q[2] == filt]; print('   E %.1f N %.1f S/N %.1f mag %.2f width %.2f cat %.1f: deep images of other nights %d, S/N there min %.1f median %.1f' % (s['e'], s['n'], s['sn'], s['mag'], s['w'], s['cat'], len(v), *( (min(q[0] for q in v), np.median([q[0] for q in v])) if v else (np.nan, np.nan))), 'same band:', [round(q[0], 1) for q in same])
n = 0
for s in A:
    if s['why'] == ['catalog']:
        v = others_at(s)
        if len(v) >= 2 and max(q[0] for q in v) < 3.5: n += 1; print('   fails only on the catalog and absent on other nights: E %.1f N %.1f mag %.2f width %.2f flag %d cat %.2f images %d' % (s['e'], s['n'], s['mag'], s['w'], s['flag'], s['cat'], len(v)))
print('   number of such sources on the whole cutout', n)
rng = np.random.default_rng(7); L = np.linalg.cholesky(cov); import copy; out = {}
PS = {c.meta['ccd']: star(c) for c in C}; print('--- artificial stars; stamps from', {k: v[1] for k, v in PS.items()}, 'stars')
for m in G.get('injmag', (20.5, 21., 21.5, 22.)):
    n = k = 0; why = {}
    for rnd in range(G.get('rounds', 8)):
        P_ = []
        while len(P_) < 10:
            u = rng.normal(size=2)
            if (u**2).sum() > LIM: continue
            q = L @ u
            if all(np.hypot(*(q - z)) > 7 for z in P_): P_.append(q)
            elif rng.random() < .02: break
        done = set()
        for c in C:
            b = copy.copy(c); b.d = c.d.copy(); f = 10**(-.4 * (m - c.zp)); st = PS[c.meta['ccd']][0]; put = []; vr = np.zeros_like(b.d)
            for z, q in enumerate(P_):
                x, y = map(float, c.pix(ra + q[0] / 3600 / cd + c.off[0] / 3600 / cd, dec + q[1] / 3600 + c.off[1] / 3600)); i, j = int(round(y)), int(round(x))
                if i < 15 or j < 15 or i > c.a.shape[0] - 16 or j > c.a.shape[1] - 16: continue
                t = sh(st, (y - i, x - j), order=3) * f; t = t + rng.normal(size=t.shape) * np.sqrt(np.maximum(t, 0) / 3.7); b.d[i - 14:i + 15, j - 14:j + 15] += np.where(c.bad[i - 14:i + 15, j - 14:j + 15], 0, t); put.append((z, q))
            if not put: continue
            b.filter(); sr = sources(b)
            for z, q in put:
                h = [s for s in sr if np.hypot(s['e'] - q[0], s['n'] - q[1]) < .8]; n += z not in done
                if z in done: continue
                done.add(z)
                if h: s = judge(max(h, key=lambda s: s['sn'])); k += not s['why']; [why.__setitem__(w, why.get(w, 0) + 1) for w in s['why']]
                else: why['not found'] = why.get('not found', 0) + 1
    out[m] = (k, n); print('  %s %.1f: %d of %d recovered (%.0f%%); reasons of loss' % (filt, m, k, n, 100 * k / max(n, 1)), why, flush=True)
json.dump({str(k): v for k, v in out.items()}, open(f'/home/user/pairE_data/inj_{nm}.json', 'w'))
