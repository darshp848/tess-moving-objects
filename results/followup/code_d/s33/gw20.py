"""Rule 3 (a) and (b): the 13 published positions of 2026 GW20 against an orbit fitted without them.  gw20.py ORBIT"""
import run, sys, json, pickle, numpy as np
from zs import D0, f
from astropy.time import Time
O = []
for l in json.load(open(D0 / 'gw20.json')).splitlines():
    t = Time(l[15:25].replace(' ', '-')).mjd + float('0' + l[25:32].strip()); O.append((t, 'rubin', 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600), int(l[44:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600, .1))
json.dump(O, open(D0 / 'ground_gw20.json', 'w')); S = pickle.load(open(D0 / sys.argv[1], 'rb'))[1]; C = f.Cloud(S, 8000, -60, 2000, seed=2, h=8.); m = np.array([o[0] for o in O]); E, N = [np.array(v) for v in zip(*[f.offsets(C.at(o[0], 'rubin'), o[2], o[3]) for o in O])]
for i in (0, 12): ra, de, L, W = C.middle(m[i], 'rubin'); print('mjd', m[i], 'middle of the region', round(ra, 5), round(de, 5), "95% size '", round(L, 2), round(W, 3), 'observed', round(O[i][2], 5), round(O[i][3], 5))
P = np.c_[E.mean(0), N.mean(0)]; c = np.median(P, 0); U = np.linalg.svd(P - c, full_matrices=False)[2]; a = (P - c) @ U.T; t = -c @ U.T; cf = np.polyfit(a[:, 0], a[:, 1], 3); r = a[:, 1] - np.polyval(cf, a[:, 0])
print('along: observed', t[0].round(1), 'orbits 0.5/2.5/50/97.5/99.5 %', np.percentile(a[:, 0], [.5, 2.5, 50, 97.5, 99.5]).round(1), 'share below', (a[:, 0] < t[0]).mean().round(3)); print('across: observed minus curve', (t[1] - np.polyval(cf, t[0])).round(2), 'orbits 0.5/99.5 %', np.percentile(r, [.5, 99.5]).round(2))
k = np.hypot(*P.T).argmin(); print('nearest orbit minus observed "', P[k].round(2)); x = m - m.mean(); g = lambda y: (x @ y) / (x @ x); print('speed, orbit minus observed "/day, over all orbits 0.5/50/99.5 %: E', np.percentile(g(E), [.5, 50, 99.5]).round(3), 'N', np.percentile(g(N), [.5, 50, 99.5]).round(3), 'error of the observed speed', round(.1 / np.sqrt(x @ x), 3))
