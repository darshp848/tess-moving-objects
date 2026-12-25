"""C44: ZTF places and eight of the Euclid places ELC000Q (MPC isolated tracklet file; measured by others) in the layout of orbfit.py. c44_obs.py ELC.txt ZTF_OBS.json OUT.json"""
import sys, json, datetime as dt, numpy as np, cloud
from search import known
L = [l for l in open(sys.argv[1]).read().split('\n') if l.strip()]; o = json.load(open(sys.argv[2])); o = [[*q[:4], q[4] if len(q) > 4 else 'ztf'] for q in o]; E = []
for a, b in zip(L[::2], L[1::2]):
    m = dt.date(int(a[15:19]), int(a[20:22]), 1).toordinal() - 678576 + float(a[23:32]) - 1; ra = 15 * (int(a[32:34]) + int(a[35:37]) / 60 + float(a[38:44]) / 3600); de = (-1 if a[44] == '-' else 1) * (int(a[45:47]) + int(a[48:50]) / 60 + float(a[51:56]) / 3600); v = [float(b[i:j].replace(' ', '')) for i, j in ((34, 46), (46, 58), (58, 70))]; E.append((m, ra, de, v))
print(len(E), E[0], E[-1])
for i in np.linspace(0, len(E) - 1, 8).astype(int): m, ra, de, v = E[i]; o.append([m, ra, de, .3, (cloud.site_xyz(None, m) + np.array(v)).tolist()])
json.dump(o, open(sys.argv[3], 'w')); print(len(o))
