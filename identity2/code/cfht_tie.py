"""CFHT places again with a cubic star tie ( Gaia DR3 with motion) instead of one shift. cfht_tie.py SINGLE.json SINGLEDIR OUT.json"""
import sys, json, numpy as np, single
from pathlib import Path
A = sys.argv[1:]; R = json.load(open(A[0])); d = Path(A[1])
for r in R:
    I = single.prep(r, d); ny, nx = I['a'].shape; X = []
    for x, y in zip(I['x'], I['y']):
        if not (25 < x < nx - 25 and 25 < y < ny - 25): continue
        q = single.cent(I['a'], x + I['sh'][0], y + I['sh'][1], I['s'])
        if q and .7 * I['s'] < q[3] < 1.4 * I['s'] and np.hypot(q[0] - x, q[1] - y) * I['px'] < 2: X.append((x, y, q[0] - x, q[1] - y))
    X = np.array(X); cx, cy = r['peak']['cx'], r['peak']['cy']; u, v = (X[:, 0] - cx) / 1000, (X[:, 1] - cy) / 1000; M = np.stack([u**a * v**b for a in range(4) for b in range(4 - a)], 1); ok = np.ones(len(X), bool)
    for _ in range(8): k = np.linalg.lstsq(M[ok], X[ok, 2:], rcond=None)[0]; e = X[:, 2:] - M @ k; s = 1.48 * np.median(abs(e[ok]), 0); ok = (abs(e) < 3 * np.maximum(s, .02)).all(1)
    err = s * np.sqrt(np.linalg.inv(M[ok].T @ M[ok])[0, 0]) * I['px']; ra, de = I['w'].all_pix2world([cx - k[0, 0]], [cy - k[0, 1]], 0); old = (r['peak']['ra'], r['peak']['dec']); r['peak'].update(ra=float(ra[0]), dec=float(de[0])); r['tie_cubic'] = dict(stars=int(ok.sum()), scatter_arcsec=(s * I['px']).round(3).tolist(), error_arcsec=err.round(3).tolist()); print(r['ccd'], 'stars', ok.sum(), 'scatter', (s * I['px']).round(3), 'error of the tie', err.round(3), 'place moves E %.3f N %.3f' % ((ra[0] - old[0]) * np.cos(np.radians(de[0])) * 3600, (de[0] - old[1]) * 3600), '%.6f %.6f' % (ra[0], de[0]))
json.dump(R, open(A[2], 'w'), indent=1)
