"""Raw look at the place in the Bok images of a13, 2025-02-24: stamp values, mask, nearest Gaia stars. python css_bok_look.py"""
import json, numpy as np, css, meas
V = [v for v in json.load(open('../../results/archive/a13_catch.json'))['images'] if 'bok' in v['source']]
M = css.loadall(V[:2], V[0]['ra'], V[0]['dec'])
for m, v in zip(M, V):
    print(m.name[-40:], 'ok', m.ok, 'fwhm', m.p[0] * m.scale, 'm5', m.m5); a = [k for k in m.__dict__]; print(a)
    e, n = css.off(v['ra'], v['dec'], 0, 0); f, s = m.flux(e, n); print('flux', f, s)
    G = m.G; d = np.hypot((G[:, 0] - v['ra']) * np.cos(np.radians(v['dec'])), G[:, 1] - v['dec']) * 3600; i = np.argsort(d)[:4]; print('stars', [(round(d[k], 1), round(float(G[k, 4]), 1)) for k in i])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; fig, ax = plt.subplots(1, 2, figsize=(9, 4.6))
for x, m in zip(ax, M):
    a = m.a; g = np.isfinite(a); print(m.name[-20:], a.shape, 'bad', m.bad.mean(), 'pct', np.percentile(a[g], [1, 25, 50, 75, 99]), 'nst', m.nst, 'zp', m.zp, 'dx dy', m.dx, m.dy, 'p', m.p, {k: m.h.get(k) for k in ('EXPTIME', 'SEEING', 'MJD', 'DATE-OBS', 'OBJECT', 'BUNIT', 'NAXIS1', 'NAXIS2')})
    b = np.where(g, a, np.nan); x.imshow(b, origin='lower', cmap='gray', vmin=np.nanpercentile(b, 2), vmax=np.nanpercentile(b, 99)); X, Y = m.w.all_world2pix(m.G[:, 0], m.G[:, 1], 0); k = m.G[:, 4] < 19; x.scatter(X[k], Y[k], s=20, facecolors='none', edgecolors='r', lw=.6); x.set_xlim(0, a.shape[1]); x.set_ylim(0, a.shape[0]); x.set_title(m.name[-20:])
fig.savefig('/tmp/claude-0/s/710951617327/scratchpad/boklook.png', dpi=75)
