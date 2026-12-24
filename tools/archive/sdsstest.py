"""Control for the SDSS catalogue test: shifted places, and what else is at the place (Pan-STARRS1 DR2 mean catalogue, other SDSS scans)."""
import sys, json, io, csv, numpy as np, ls1, places
o = json.load(open(sys.argv[1])); rng = np.random.default_rng(3)
for z in sys.argv[2:]:
    jd, run, rm = z.split(); rm = float(rm); L = json.load(open(f'{ls1.SP}/sdss_{run}.json')); p = places.places(o, [(float(jd), '645')])[0]; iv = np.linalg.inv(np.array(p['cov']) + np.eye(2) * .3 ** 2); c = np.cos(np.radians(p['dec']))
    t = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', dict(ra=f"{p['ra']:.5f}", dec=f"{p['dec']:.5f}", radius=.025, pagesize=50000, columns='[raMean,decMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag]')).text; P = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); T = []
    for x in L:
        m, e = [np.array([float(x[k]) for k in v]) for v in (('g', 'r', 'i', 'z'), ('eg', 'er', 'ei', 'ez'))]; sn = np.sqrt(((1.0857 / np.where(e > 0, e, 99)) ** 2).sum()); E, N = (float(x['ra']) - p['ra']) * c * 3600, (float(x['dec']) - p['dec']) * 3600
        s = np.hypot((P[:, 0] - float(x['ra'])) * c, P[:, 1] - float(x['dec'])) * 3600; near = P[s < 1.0]; T.append((E, N, sn, float(x['r']), int(x['mode']), int(x['type']), len(near), s.min(), near[:, 2].max() if len(near) else 0))
    T = np.array(T); ok = (T[:, 2] >= 5) & (abs(T[:, 3] - rm) < .7) & (T[:, 6] == 0); h = lambda d: ((((T[:, :2] - d) @ iv) * (T[:, :2] - d)).sum(1) < 5.99)
    for k in np.where(h(np.zeros(2)))[0]: print('run', run, 'at the place: E %.2f N %.2f S/N %.1f r %.2f mode %d type %d; PS1 objects within 1": %d, nearest %.1f"' % tuple(T[k][:8]))
    n = 0
    for _ in range(300): a, r = rng.uniform(0, 2 * np.pi), rng.uniform(10, 55); n += (h(np.array([r * np.cos(a), r * np.sin(a)])) & ok).any()
    print('   detections in the box', len(T), 'that pass brightness and PS1 test', int(ok.sum()), '; shifted places that pass', n, 'of 300')
