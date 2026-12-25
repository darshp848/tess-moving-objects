"""For the images that were not used: is the whole strip masked?  unused.py WORKDIR"""
from quality import *
L = json.load(open(HERE + '/ps1_all.json')); Q = {}; F = Family(); G = np.arange(-105, 105.1, 1)
for r in json.load(open(HERE + '/quality.json')): Q.setdefault(r['id'], []).append(r)
for q in L:
    if any('err' not in r for r in Q[q['id']]): continue
    N = F.nodes([(Time(q['mjd'], format='mjd', scale='tai') + 22 / 86400).utc.isot], 'F51', T=(0,))[0][:, 0]
    for f in q['files']:
        z = load(paths(f, q)[0])
        if z is None: print(q['id'], 'no cutout'); continue
        d, w, h = z; x, y = w.all_world2pix(CubicSpline(F.s, N[:, 0])(G), CubicSpline(F.s, N[:, 1])(G), 0); i, j = np.round(y).astype(int), np.round(x).astype(int); ok = (i >= 0) & (j >= 0) & (i < d.shape[0]) & (j < d.shape[1]); g = np.zeros(len(G), bool); g[ok] = np.isfinite(d[i[ok], j[ok]]); k = int(np.argmin(abs(G + 23))); print(q['id'], 'good pixels on the strip %.2f' % g.mean(), 'within 3 arcsec of the accepted place %.2f' % g[k-3:k+4].mean())
