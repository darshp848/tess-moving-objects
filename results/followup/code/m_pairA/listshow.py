import json, numpy as np, orb
Z = np.load('/home/user/pairA_data/cloud.npz'); X, V = Z['X'][::4], Z['V'][::4]
R = [r for r in json.load(open('/home/user/pairA_data/lists/ssois.json'))]; R.sort(key=lambda r: r['mjd']); tt, O = orb.ctio(np.array([r['mjd'] for r in R]) + 2400000.5); a, d, D = orb.seen(X, V, tt, O)
for j, r in enumerate(R):
    x, y, e, c = orb.ell(a[:, j], d[:, j]); w = np.sqrt(np.linalg.eigvalsh(c)); r.update(pra=x, pdec=y, s=w.tolist())
    if r['archive'] == 'decam': print(r['image'], '%.5f' % r['mjd'], r['filt'], r['exptime'], 'cloud %.5f %.5f sig %.1f %.1f' % (x, y, *w), 'ssois minus cloud %.0f %.0f' % ((r['ra'] - x) * 3600 * np.cos(np.radians(y)), (r['dec'] - y) * 3600))
