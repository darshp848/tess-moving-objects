"""Size of the orbit cloud by date. No image is touched."""
import pickle, run, numpy as np
from zs import D0, f
h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); C = f.Cloud(S, 1500, -420, 420); m0 = C.T0 - 2400000.5; print('mjd0', m0, 'chain', S['chain'].shape)
for d in (-365, -180, -90, -60, -45, -32, -16, -8, 0, 8, 16, 32, 45, 60, 90, 180, 365): ra, de, L, W = C.middle(m0 + d, 'ztf'); print(d, round(ra, 5), round(de, 5), 'length', round(L, 2), 'width', round(W, 2), 'arcmin')
