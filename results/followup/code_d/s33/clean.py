"""Set with stars and pixels over 4.5 sigma masked, one night at most 20% of the weight, cut to half size 100.  clean.py NAME OUT"""
import run, sys, numpy as np
from zs import D0
import steps, stars
s = steps.Set_([sys.argv[1]]); p = .08; stars.mask(s, stars.gaia(s.ra.min() - p, s.ra.max() + p, s.de.min() - p, s.de.max() + p)); out = {}
for i, k in enumerate(s.k):
    r = s.psi[i] / np.sqrt(np.maximum(s.phi[i], 1e-12)); q = np.abs(r) > 4.5 * 1.48 * np.median(np.abs(r[s.phi[i] > 0])); c = s.H; z = np.s_[c - 100:c + 101, c - 100:c + 101]; out[k] = np.array([np.where(q, 0, s.psi[i])[z], np.where(q, 0, s.phi[i])[z]], 'f4'); out['m_' + k] = np.array([s.t[i], s.ra[i], s.de[i]])
np.savez(D0 / f'cut_{sys.argv[2]}.npz', **out); print(len(s.k))
