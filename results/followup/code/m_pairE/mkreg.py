import json, numpy as np, orb
Z = np.load('/home/user/pairE_data/cloud.npz'); X, V = Z['X'], Z['V']; L = [('D', 'c4d_191107_012713', 58794.060580, 90, 'i'), ('E', 'c4d_191107_015141', 58794.077559, 90, 'i'), ('A', 'c4d_201125_012857', 59178.061781, 90, 'i'), ('C', 'c4d_210922_040702', 59479.171558, 90, 'z'), ('B', 'c4d_211119_004953', 59537.034651, 90, 'z')]
tt, O = orb.ctio(np.array([l[2] + l[3] / 2 / 86400 for l in L]) + 2400000.5); r, d, D = orb.seen(X, V, tt, O); R = {}
for j, l in enumerate(L): a, b, e, c = orb.ell(r[:, j], d[:, j]); R[l[0]] = dict(key=l[1], mjd=l[2], exptime=l[3], filt=l[4], ra=a, dec=b, cov=c.tolist())
json.dump(R, open('/home/user/pairE_data/regions.json', 'w'), indent=1)
