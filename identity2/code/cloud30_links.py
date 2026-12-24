"""30,000 orbits from the joint fit of two TESS lines -> OUT/NAME_cloud.npz.  python cloud30.py LINKER_DIR OUT   (needs data/tracks.json for A13; tracks of the controls are made here)"""
import sys, os, numpy as np
L, O = sys.argv[1:3]; import json; T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/tracks.json')))['groups']; pp = lambda s: (lambda p: ('s%04d_%s_%s' % (int(p[0][1:]), p[1], p[2]), p[3], float(p[4]), float(p[5])))(s.split('-')); G = {k: [pp(s) for s in T[k]] for k in sys.argv[3:]}; os.chdir(L); sys.path[:0] = [L + '/tools/p', L, os.path.dirname(os.path.abspath(__file__))]
import third
for k, v in G.items():
    t = [third.track(f, m, x, y) for f, m, x, y in v]; q, D, P = third.cloud(t, 30000); np.savez(f'{O}/{k}_cloud.npz', P=P, F=D.F, o0=D.o0, t0=D.t0, mid=[(a['line']['start'] + a['line']['stop']) / 2 for a in t], V=[a['V'] or 0 for a in t]); print(k, {x: round(q[x], 3) for x in ('chi2', 'a', 'e', 'i', 'r', 'sigma_r')}, [(a['z'], a['V']) for a in t])
