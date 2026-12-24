"""Cutouts only.  cuts.py ORBIT NAME HALF"""
import run, sys, json, pickle
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); L = json.load(open(D0 / f'list_{sys.argv[2]}.json')); d = [r['day'] for r in L]; D = f.ztf_cutouts(f.Cloud(S, 1500, min(d) - 30, max(d) + 30), L, D0 / f'cut_{sys.argv[2]}.npz', half=int(sys.argv[3]), minlim=19.4); print(len(L), sum(k.startswith('m_') for k in D))
