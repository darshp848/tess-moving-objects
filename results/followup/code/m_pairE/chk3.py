import sys, json, numpy as np; sys.path[:0] = ['/home/user/pairE_data/linker/tools/c', '.']
import orb, ephem
J = json.load(open('/home/user/pairE_data/tracks3.json')); Z = np.load('/home/user/pairE_data/cloud.npz'); X, V = Z['X'][::10], Z['V'][::10]; b = np.argmin(Z['chi2'][::10])
for t in J['tracks']:
    k = [0, 15, 30, 45, 60]; tt = np.array(t['t'])[k]; s = np.array(t['sky'])[k]; r, d, _ = orb.seen(X, V, tt, ephem.tess(tt)); e = (r - s[:, 0]) * np.cos(np.radians(s[:, 1])) * 3600; n = (d - s[:, 1]) * 3600; print('two-sector cloud minus the TESS path point by point, E:', np.median(e, 0).round(1), 'N:', np.median(n, 0).round(1), 'sd', e.std(0).round(1), n.std(0).round(1))
