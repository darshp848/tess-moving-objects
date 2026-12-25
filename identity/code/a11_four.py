"""The four objects the orbit screen kept for A11 (last date only): their place against ours on 2 October 2018 and 13 August 2014. a11_four.py ../data/ours.json ../results/screen_orbits.json"""
import sys, json, numpy as np, core, screen_orb as so
from screen_pos import prep, DAYS, T0
o = json.load(open(sys.argv[1]))['A11']; N = {x['name'] for x in json.load(open(sys.argv[2]))['A11']['mpc']['kept']}; L = [l for l in so.mpc() if l[0] in N]; V = np.array([l[1:8] for l in L], float); T = np.tile([2456882.5, 2458393.5, 2458393.5], (len(L), 1)); OB = np.stack([core.earth(T[:, m]) for m in range(3)], 1); U, _ = so.places(V[:, 0], V[:, 1], *map(np.radians, V.T[2:5]), V[:, 5], V[:, 6], T, OB, so.Q, core.P, core.MASS, core.TG); D = prep(o)[2]
for j, l in enumerate(L): print(l[0], [round(float(np.degrees(np.arccos(D[int((T[j, m] - T0) / 2)] @ U[j, m]))), 1) for m in (0, 1)], 'deg from A11 in 2014 and 2018')
