"""12 July 2019 z: how often does a random place have a star-like source of S/N 5 to 9 within 0.5 arcsec? Counts every source, fixed ones too, in 900 x 900 pixels round the object."""
from A32_measure import *; from scipy.ndimage import maximum_filter
m = json.load(open('meas.json'))['c4d_190712_000349']; s = Chip(m['chip']); x, y = m['x'], m['y']; R = 450; nz = m['noise']
i0, j0 = max(12, int(x) - R), max(12, int(y) - R); G = s.G[j0:int(y) + R, i0:int(x) + R]; sg = mad(G); q = np.argwhere((G == maximum_filter(G, 7)) & (G - np.median(G) > 4 * sg)); n = 0; allb = 0
for a, b in q:
    f = s.fit(b + i0, a + j0)
    if not f or not 5 <= f['flux'] / nz: continue
    allb += 1
    if f['flux'] / nz > 9 or s.bad[a + j0 - 3:a + j0 + 4, b + i0 - 3:b + i0 + 4].any(): continue
    e = s.ell(f['x'], f['y'], s0=s.width)
    if e and .7 < e[2] / s.width < 1.4 and e[3] < 1.6: n += 1
A = G.size * s.scale**2; print('peaks', len(q), 'S/N>=5', allb, 'star-like 5-9', n, 'area arcsec2', A, 'per place within 0.5 arcsec', n * np.pi * .25 / A, 'within 1', n * np.pi / A)
