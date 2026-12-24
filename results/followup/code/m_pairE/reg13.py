"""reg13.py: regions of the reachable exposures on cloud13.npz (13 arcsec shift per sector and axis) -> regions13.json. No pixels."""
import json, numpy as np, orb
Z = np.load('/home/user/pairE_data/cloud13.npz'); X, V = Z['X'], Z['V']; R0 = json.load(open('/home/user/pairE_data/regions3.json')); R = [r for r in sorted(R0.values(), key=lambda r: r['mjd']) if r['reach']]
tt, O = orb.ctio(np.array([r['mjd'] + r['exptime'] / 2 / 86400 for r in R]) + 2400000.5); a, d, D = orb.seen(X, V, tt, O); out = {}
el = orb.elements(X, V); print({k: np.round(np.percentile(v, [2.5, 50, 97.5]), 3).tolist() for k, v in el.items()})
for j, r in enumerate(R):
    x, y, e, c = orb.ell(a[:, j], d[:, j]); w, U = np.linalg.eigh(c); q = dict(r); q.update(ra=x, dec=y, cov=c.tolist(), sig=np.sqrt(w).tolist(), pa=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180), dist=float(np.median(D[:, j]))); out[r['key']] = q; cd = np.cos(np.radians(y)); g = r['reach'][0]
    print('%s %s %.6f %.5f %.5f sigma %.1f x %.1f PA %.0f | moved from the old middle E %.1f N %.1f | half size of the 95%% box E %.0f N %.0f | CCD %s x %.0f y %.0f | dist %.2f' % (r['key'], r['filt'], r['mjd'], x, y, *np.sqrt(w), q['pa'], (x - r['ra']) * cd * 3600, (y - r['dec']) * 3600, 2.448 * np.sqrt(c[0, 0]), 2.448 * np.sqrt(c[1, 1]), g[1], g[2], g[3], q['dist']))
json.dump(out, open('/home/user/pairE_data/regions13.json', 'w'), indent=1)
