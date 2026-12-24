"""Bad-pixel map values at the 16 DECam sightings. The pixel place is worked out again from RA, Dec with the map's own sky solution."""
import json, sys, time, warnings
sys.path.insert(0, 'pylib'); warnings.filterwarnings('ignore')
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
NAME = {1: 'bad pixel', 2: 'no value', 3: 'saturated', 4: 'bleed trail', 5: 'cosmic ray', 6: 'low weight', 7: 'differs from stack', 8: 'long streak'}
def one(w):
    who, n, num, x, y, ra, de, sn = w
    with fits.open(f'dq/{n}.fits.fz') as F:
        best = None
        for h in F[1:]:
            H = h.header
            if num is not None and H.get('CCDNUM') != num: continue
            px, py = WCS(H).all_world2pix(ra, de, 1, quiet=True)
            if 0 < px < 2047 and 0 < py < 4095: best = (h, float(px), float(py)); break
        if not best: return f'{who} {n}: no chip holds the place'
        h, px, py = best; M = h.data; chip = f"{h.header.get('EXTNAME')} ({h.header.get('CCDNUM')})"
    i, j = int(round(px)) - 1, int(round(py)) - 1; Y, X = np.ogrid[:M.shape[0], :M.shape[1]]; R = np.hypot(X - (px - 1), Y - (py - 1)); out = []
    for r in (2, 5, 10): v = M[R <= r]; out.append(f"within {r} px {int((v > 0).sum())} of {v.size}" + (' ' + str({NAME.get(int(k), int(k)): int((v == k).sum()) for k in np.unique(v[v > 0])}) if (v > 0).any() else ''))
    near = {NAME.get(int(k), int(k)): round(float(R[M == k].min())) for k in np.unique(M[M > 0])}
    return f"{who} {n} {chip} S/N {sn:.1f}: place {px:.1f} {py:.1f}, list said {x:.1f} {y:.1f} (diff {px - x:+.1f} {py - y:+.1f}); flagged pixels: " + '; '.join(out) + f"; nearest of each kind in px {near}; chip flagged {100 * (M > 0).mean():.1f}%"
with ThreadPoolExecutor(3) as ex:
    for s in ex.map(one, json.load(open('dq/list.json'))): print(s)
print('seconds', round(time.time() - T0))
