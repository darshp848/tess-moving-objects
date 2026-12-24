"""30,000 orbits from the joint fit of two TESS lines -> OUT/NAME_cloud.npz.  python cloud30.py LINKER_DIR OUT   (needs data/tracks.json for A13; tracks of the controls are made here)"""
import sys, os, numpy as np
L, O = sys.argv[1:3]; os.chdir(L); sys.path[:0] = [L + '/tools/p', L, os.path.dirname(os.path.abspath(__file__))]
import third
G = dict(A13=[('s0020_1_1', 1120.4, 1823.7), ('s0047_1_1', 1704.9, 1823.1)], P9=[('s0020_1_1', 331.0, 364.0), ('s0047_1_1', 830.6, 576.2)], TNO3=[('s0020_1_1', 534.1, 725.0), ('s0047_1_1', 1179.9, 886.4)])
for k, v in G.items():
    t = [third.track(f, 'slow', x, y) for f, x, y in v]; q, D, P = third.cloud(t, 30000); np.savez(f'{O}/{k}_cloud.npz', P=P, F=D.F, o0=D.o0, t0=D.t0, mid=[(a['line']['start'] + a['line']['stop']) / 2 for a in t], V=[a['V'] or 0 for a in t]); print(k, {x: round(q[x], 3) for x in ('chi2', 'a', 'e', 'i', 'r', 'sigma_r')}, [(a['z'], a['V']) for a in t])
