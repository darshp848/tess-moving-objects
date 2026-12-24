"""Spread of the allowed orbits by date, no images.  region.py ORBIT day ..."""
import run, sys, pickle, numpy as np
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); d = [float(x) for x in sys.argv[2:]]; C = f.Cloud(S, 2000, min(d) - 30, max(d) + 30); m = C.T0 - 2400000.5
for x in d: ra, de, L, W = C.middle(m + x, 'ztf'); E, N = f.offsets(C.at(m + x, 'ztf'), ra, de); print(x, round(ra, 5), round(de, 5), "region '", round(L, 2), round(W, 2), '99.5% E, N "', np.percentile(np.abs(E), 99.5).round(1), np.percentile(np.abs(N), 99.5).round(1))
