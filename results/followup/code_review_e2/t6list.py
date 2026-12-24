"""Claim 1, T6: places from my seven-position orbit in DECam exposures of 2020 to 2024 that the viewer lists (lists only, no pixels)."""
import json, numpy as np, orb, dec
from astropy.time import Time
f = json.load(open('/root/work/rev2/fit_all.json')); X = np.array(f['X']); XX = np.vstack([X, np.random.default_rng(5).multivariate_normal(X, np.array(f['cov']), 400)]); T = orb.Traj(XX, f['jd0'], 2458100., 2460400.)
def place(mjd):
    p, jd = orb.site_ctio(mjd); ra, de, r = T.sky(jd, p); c = np.cos(np.radians(de[0, 0])); V = np.cov(np.array([(ra[0, 1:] - ra[0, 0]) * c * 3600, (de[0, 1:] - de[0, 0]) * 3600])); w, U = np.linalg.eigh(V); return float(ra[0, 0]), float(de[0, 0]), float(np.sqrt(w[1])), float(np.sqrt(w[0])), float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180), V.tolist()
out = {}; seen = set()
for d in ('2019-12-01', '2020-02-01', '2020-02-10', '2020-11-26', '2021-02-03', '2021-02-24', '2021-03-03', '2021-05-02', '2023-12-22', '2024-01-09'):
    m = Time(d).mjd; ra, de, a, b, pa, V = place(m); L = dec.exposures(ra, de); print(d, 'place %.4f %.4f, 1 sigma %.1f x %.1f; listed %d' % (ra, de, a, b, len(L)), flush=True)
    for e, (lay, cc, band) in sorted(L.items()):
        t = Time('20%s-%s-%sT%s:%s:%s' % (e[4:6], e[6:8], e[8:10], e[11:13], e[13:15], e[15:17])).mjd
        if abs(t - m) > 12 or e in seen: continue
        seen.add(e); ra2, de2, a2, b2, pa2, V2 = place(t + 45 / 86400); L2 = dec.exposures(ra2, de2)
        if e in L2: out[e] = dict(layer=L2[e][0], ccd=L2[e][1], band=L2[e][2], ra=ra2, dec=de2, major=a2, minor=b2, pa=pa2, cov=V2, mjd=t + 45 / 86400); print('   ', e, L2[e][1], band, 'RA %.5f Dec %.5f, 1 sigma %.1f x %.1f arcsec, PA %.0f' % (ra2, de2, a2, b2, pa2), flush=True)
json.dump(out, open('/root/work/rev2/t6.json', 'w'))
