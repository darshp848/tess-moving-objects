"""Reviewer, C54: (a) in the session's source lists of the six clear CFHT images (look6.txt): star-like sources of r 20.9 to 22.9 inside the listed ellipse, with and
without a Pan-STARRS catalogue star within 1 arcsec; (b) the Pan-STARRS stack pictures (r, i) at the CFHT place: aperture S/N there. c54ps1.py S_DIR RA DEC"""
import sys, re, io, numpy as np, requests
S, ra, de = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); cur = None; N = {}
for l in open(S + '/work/c54/look6.txt'):
    if l.startswith('=='): cur = l.split()[1]; N[cur] = [0, 0, []]; continue
    m = re.search(r"'nsig': ([\d.]+), 'sn': ([\d.]+), 'mag': np.float64\(([\d.]+)\), 'width': np.float64\(([\d.]+)\), 'ratio': ([\d.]+), 'ps1': ([\d.]+)", l)
    if m and cur:
        ns, sn, mag, wd, rt, ps = map(float, m.groups())
        if .7 <= wd <= 1.4 and 20.9 <= mag <= 22.9 and ns <= 3: N[cur][0 if ps <= 1 else 1] += 1; (ps > 1) and N[cur][2].append((ns, sn, mag, ps))
for k, v in N.items(): print(k, 'star-like, r 20.9 to 22.9, inside 3 sigma: with a Pan-STARRS star %d, without %d' % (v[0], v[1]), v[2])
UA = {'User-Agent': 'astro-research-client/1.0'}
try:
    t = requests.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', params=dict(ra=ra, dec=de, filters='gri'), headers=UA, timeout=25).text.split('\n'); from astropy.io import fits
    for l in t[1:]:
        q = l.split()
        if len(q) < 8: continue
        r = requests.get('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?ra=%.6f&dec=%.6f&size=120&format=fits&red=%s' % (ra, de, q[7]), headers=UA, timeout=40); a = fits.open(io.BytesIO(r.content))[0].data.astype(float); n = a.shape[0]; vv, uu = np.mgrid[0:n, 0:n]; ap = lambda x, y: a[np.hypot(uu - x, vv - y) <= 3].sum(); rng = np.random.default_rng(1); V = np.array([ap(*rng.uniform(8, n - 8, 2)) for _ in range(400)]); V = V[np.isfinite(V)]; md = np.median(V); sd = 1.4826 * np.median(abs(V - md)); c = n / 2 - .5
        best = max(ap(c + i, c + j) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)); print('Pan-STARRS stack %s: aperture (0.75 arcsec radius) at the place S/N %.1f; highest within 0.5 arcsec %.1f; share of empty apertures above that %.2f' % (q[4], (ap(c, c) - md) / sd, (best - md) / sd, (V > best).mean()))
except Exception as e: print('Pan-STARRS pictures failed:', repr(e)[:120])
