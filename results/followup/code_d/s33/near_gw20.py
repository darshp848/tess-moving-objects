"""Starting orbits for the joint fit: the 400 states nearest to the published positions."""
import run, json, pickle, numpy as np
from zs import D0, f, orbit
h, S = pickle.load(open(D0 / 'orbit6.pkl', 'rb')); O = json.load(open(D0 / 'ground_gw20.json')); c = np.unique(S['chain'], axis=0); C = f.Cloud(dict(S, chain=c, chain_z=np.zeros(len(c))), len(c), -60, 2000, seed=0, h=8.); k = np.random.default_rng(0).choice(len(c), len(c), replace=False); d = sum(np.hypot(*f.offsets(C.at(o[0], 'rubin'), o[2], o[3])) for o in (O[0], O[6], O[12])) / 3; g = np.argsort(d)[:400]; print('distances "', d[g[[0, 100, 399]]].round(2)); pickle.dump((h, dict(S, chain=c[k[g]])), open(D0 / 'orbit6n.pkl', 'wb'))
