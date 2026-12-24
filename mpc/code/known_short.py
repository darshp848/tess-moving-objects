"""Distant MPC orbits at their OWN first and last observation (a short-arc orbit is right only then) against our three tracks. Two-body from the epoch of the orbit."""
import sys, gzip, json, datetime as dt, numpy as np; sys.path.insert(0, sys.path[0]); import known as k; from orbit import *
T = {n: json.load(open(f)) for n, f in (a.split('=') for a in sys.argv[1:])}; R, end = [], []; B = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
for f, op in ((k.W + 'MPCORB.DAT.gz', gzip.open), (k.W + 'DAILY.DAT', open)):
    for l in op(f, 'rt', encoding='latin1'):
        if len(l) < 202 or l[0] == '-': continue
        try: e, a, M, w, N, i = (float(l[p:q]) for p, q in ((70, 79), (92, 103), (26, 35), (37, 46), (48, 57), (59, 68)))
        except ValueError: continue
        if a * (1 + e) < 7.5 or e >= 1: continue
        s = l[20:25]; jd = dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B[s[3]], B[s[4]]).toordinal() + 1721424.5; last = dt.date(int(l[194:198]), max(1, int(l[198:200])), max(1, int(l[200:202]))).toordinal() + 1721425.; arc = l[127:136]; first = last - float(arc[:4]) if 'days' in arc else dt.date(int(arc[:4]), 7, 1).toordinal() + 1721424.5
        R.append((l[166:194].strip(), jd, a, e, i, N, w, M, arc)); end.append((first, last))
end = np.array(end); 
for n, d in T.items():
    sp = k.track(np.array(d['x']), d['ep'], 2446000., 2461405.); best = []
    for c in (0, 1):
        t = np.clip(end[:, c], 2446000., 2461400.); q = np.array([r[1:8] for r in R], float); v = np.zeros((len(R), 3))
        for u in np.unique(t): m = np.flatnonzero(t == u); v[m] = k.kep([R[j] for j in m], u - .15) + K[0, 10].compute(u) / AU - k.geo([u])[0]
        v /= np.linalg.norm(v, axis=1)[:, None]; s = np.degrees(np.linalg.norm(v - sp(t), axis=1)); best.append(s); 
    m = np.minimum(*best); o = np.argsort(m)[:5]; print(n, 'nearest at own first or last date:', [(R[j][0], round(float(best[0][j]), 2), round(float(best[1][j]), 2), R[j][2:6], R[j][8]) for j in o])
