"""Regions of all exposures on the three-sector orbit cloud -> regions3.json, and a table. No pixels."""
import json, re, numpy as np, orb, im
Z = np.load('/home/user/pairE_data/cloud3.npz'); X, V = Z['X'], Z['V']; E = {}
for k, r in json.load(open('/home/user/pairE_data/lists/viewer3.json'))['exposures'].items(): E[k] = dict(key=k, mjd=r['mjd'], exptime=r['exptime'], filt=r['filt'], src='viewer')
for r in json.load(open('/home/user/pairE_data/lists/ssois3.json')):
    k = r['image'][:17]
    if r['archive'] == 'decam' and k.startswith('c4d') and k not in E: E[k] = dict(key=k, mjd=r['mjd'] - r['exptime'] / 2 / 86400, exptime=r['exptime'], filt=r['filt'][:1], src='ssois')
R = sorted(E.values(), key=lambda r: r['mjd']); tt, O = orb.ctio(np.array([r['mjd'] + r['exptime'] / 2 / 86400 for r in R]) + 2400000.5); a, d, D = orb.seen(X, V, tt, O); a2, d2, _ = orb.seen(X[::10], V[::10], *orb.ctio(np.array([r['mjd'] + .02 for r in R]) + 2400000.5)); a1, d1, _ = orb.seen(X[::10], V[::10], *orb.ctio(np.array([r['mjd'] for r in R]) + 2400000.5)); out = {}
for j, r in enumerate(R):
    x, y, e, c = orb.ell(a[:, j], d[:, j]); w, U = np.linalg.eigh(c); L = []
    for lay in ('ls-dr10', 'ls-dr11'):
        for o in im.listing(x, y, lay):
            if o['key'] == r['key']: L.append((lay, o['ccd'], o['x'], o['y'])); r['mjd'] = o['mjd']; r['exptime'] = o['exptime']; r['filt'] = o['filt']
    r.update(ra=x, dec=y, cov=c.tolist(), sig=np.sqrt(w).tolist(), pa=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180), dist=float(np.median(D[:, j])), rate=[float(np.median(a2[:, j] - a1[:, j]) * np.cos(np.radians(y)) * 3600 / .48), float(np.median(d2[:, j] - d1[:, j]) * 3600 / .48)], reach=L); out[r['key']] = r
    print(r['key'], r['filt'], '%3.0fs' % r['exptime'], '%.6f' % r['mjd'], '%.5f %.5f' % (x, y), '%.1f x %.1f PA %.0f' % (*np.sqrt(w), r['pa']), 'rate %.2f %.2f' % tuple(r['rate']), r['src'], [l[:2] for l in L], flush=True)
json.dump(out, open('/home/user/pairE_data/regions3.json', 'w'), indent=1)
