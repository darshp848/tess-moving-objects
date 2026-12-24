"""Size of an orbit cloud by date. No image is touched.  size.py ORBIT day ..."""
import run, sys, pickle, numpy as np
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); C = f.Cloud(S, 1500, -900, 420); m0 = C.T0 - 2400000.5; print('hit', {k: h[k] for k in ('x', 'y', 'vx', 'vy') if k in h}, 'mjd0', m0, 'chain', S['chain'].shape, {k: np.percentile(v, [2.5, 50, 97.5]).round(2).tolist() for k, v in S['el'].items()})
for d in map(float, sys.argv[2:]): ra, de, L, W = C.middle(m0 + d, 'ztf'); print(d, round(ra, 5), round(de, 5), 'length', round(L, 2), 'width', round(W, 2), 'arcmin', flush=True)
