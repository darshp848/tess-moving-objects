"""Orbit with the places so far, then places of all CFHT images. cfht_step.py SIGNAL OBS.json PRED_IN.json PRED_OUT.json"""
import json, sys, cloud, orbfit, numpy as np
no, of, pi, po = sys.argv[1:5]; o = [tuple([*q[:4], np.array(q[4]) if isinstance(q[4], list) else q[4]]) for q in json.load(open(of))]; C = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C, o); print('chi2 %.1f chance %.3f' % (f['chi'], f['prob']), f['el']); print(f['res']); X, V = C.m.state(orbfit.draws(f, 1000)); print({k: np.percentile(v, [16, 50, 84]).round(4).tolist() for k, v in orbfit.orbit.elements(X, V).items() if k in ('a', 'e', 'i', 'q', 'r', 'node', 'peri')})
P = json.load(open(pi)); W = orbfit.where(f, [e['mjd'] for e in P], ['cfht'] * len(P), n=1500)
for e, w in zip(P, W): x = np.c_[(w[4] - w[0]) * np.cos(np.radians(w[1])), w[5] - w[1]]; v = np.linalg.eigh(np.cov(x.T))[1][:, 1]; e.update(ra=round(w[0], 6), dec=round(w[1], 6), sig=[round(w[2], 2), round(w[3], 2)], pa=float(np.degrees(np.arctan2(v[0], v[1])))); print(e['obs'], round(e['mjd'], 4), e['band'], e['ra'], e['dec'], e['sig'])
json.dump(P, open(po, 'w'))
