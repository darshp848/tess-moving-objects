"""Predicted place and error (1 sigma, along and across) at given exposures, and the CCD pixel.  pred.py ORBIT"""
import run, sys, json, pickle, numpy as np
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); C = f.Cloud(S, 1500, -900, 30, h=4.)
for x in json.load(open(D0 / 'declist.json')):
    U = C.at(x['t'], 'decam'); ra, de, L, W = C.middle(x['t'], 'decam'); E, N = f.offsets(U, ra, de); l = np.sqrt(np.linalg.eigvalsh(np.cov(E, N))); o = []
    for lay in ('ls-dr10',):
        for c, ref in f.legacy_at(ra, de, lay):
            if ref == x['exposure'][:17]: a, w = f.ccd_image(c, lay, D0 / 'dec'); X, Y = w.all_world2pix(ra, de, 0); o.append((c, round(float(X)), round(float(Y))))
    print(x['exposure'][:17], x['filt'], 'day', round(x['day'], 2), 'RA %.6f Dec %.6f' % (ra, de), 'error "', l[::-1].round(2), o, flush=True)
