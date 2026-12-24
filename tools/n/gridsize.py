"""Tracks per tile for a CCD-sector before it is loaded (one header and the TESS positions only).
usage, from the code worktree: python tools/n/gridsize.py SECTOR CAM CCD      A normal field has 15,000 to 35,000 fast tracks."""
import sys, time, numpy as np; sys.path.insert(0, '.')
from search import geom, known, load
from astropy.wcs import WCS
s, c, k = map(int, sys.argv[1:4]); F = known.field(s, c, k); h = F['header']
from astropy.io import fits
H = fits.Header()
for a, b in h.items():
    try: H[a] = b
    except Exception: pass
w = WCS(H).deepcopy(); w.wcs.crpix = w.wcs.crpix - [44, 0]                    # trimmed columns; a few px do not matter here
t = np.arange(F['t0'], F['t1'], 1 / 24); obs = geom.observer(t)
for mode in ('fast', 'slow'):
    q = t[::3] if mode == 'slow' else t; n = []
    for x, y in ((128, 128), (1024, 1024), (1920, 1920)):
        T = geom.Tile(w, x, y, q, obs, float((q[0] + q[-1]) / 2)); par, ng = geom.tracks(T, geom.RANGES[mode]); n.append(len(par))
    print(f's{s:04}_{c}_{k}', mode, 'tracks per tile at three places', n, flush=True)
