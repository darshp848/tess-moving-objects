"""Worker N: plane of the S9 + S35 orbit against every MPCORB orbit with a > 8 au (file of 24 Dec 2026) and the JPL comets. Needs session P's code in /home/user/revp."""
import sys, numpy as np; sys.path[:0] = ['/home/user/revp/tools/p']; sys.argv = ['x', 's0009_1_1', 'fast', '313.4', '692.8', 's0035_2_3', 'fast', '1375.1', '540.1']
import third, ahead, lite
from lite import link, known, ephem
a = sys.argv; t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = third.cloud(t)
import gzip; from search import orbit
k = int(round(D.t0 - link.PT[0])); X = []; V = []
for p in P: u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X.append(D.o0 + u / p[4] - link.PP[k, 0]); V.append((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2)
E = orbit.elements(np.array(X), np.array(V)); print({k: (round(float(v[0]), 3), np.nanpercentile(v[1:], [2.5, 97.5]).round(3).tolist()) for k, v in E.items()})
pole = lambda i, n: np.array([np.sin(np.radians(i)) * np.sin(np.radians(n)), -np.sin(np.radians(i)) * np.cos(np.radians(n)), np.cos(np.radians(i))]); me = pole(E['i'][0], E['node'][0]); R = []; n = 0
for l in gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz', 'rt', errors='replace'):
    if len(l) < 180: continue
    try: a = float(l[92:103]); i = float(l[59:68]); O = float(l[48:57]); e = float(l[70:79])
    except ValueError: continue
    if a < 8: continue
    n += 1; R.append((np.degrees(np.arccos(np.clip(me @ pole(i, O), -1, 1))), l[166:194].strip(), a, e, i, O, float(l[37:46]), l[8:13]))
print(n, 'orbits with a > 8'); [print('%.2f deg' % r[0], *r[1:]) for r in sorted(R)[:6]]
import json; C = json.load(open('/home/user/tess_cache/known/comets.json')); f = C.get('fields'); print(f)
if f:
    i, o = f.index('i'), f.index('om'); q = sorted((np.degrees(np.arccos(np.clip(me @ pole(float(c[i]), float(c[o])), -1, 1))), c) for c in C['data'] if c[i] and c[o])[:5]; [print('comet %.2f' % a, b) for a, b in q]
