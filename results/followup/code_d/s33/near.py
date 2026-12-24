"""Cutouts of the primary-test images for the orbit fit, and a ground.json without weight (the fit then rests on TESS and ZTF only)."""
import run, json, pickle
from zs import D0, f
import steps
A = json.load(open(D0 / 'archives.json'))['ztf']; L = [r for r in A if abs(r['day']) <= 16.5]; json.dump(L, open(D0 / 'list_near.json', 'w'))
h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); C = f.Cloud(S, 1500, -60, 60); m = C.T0 - 2400000.5 + 9; ra, de, *_ = C.middle(m, 'ztf'); json.dump([[m, 'ztf', ra, de, 1e5]], open(D0 / 'ground.json', 'w'))
D = f.ztf_cutouts(C, L, D0 / 'cut_near.npz', half=steps.HALF, minlim=19.4); print('images', sum(k.startswith('m_') for k in D))
