"""Known-object checks of the final orbit: writes the inputs for tools/d/known.py (tracks in both TESS sectors) and tools/d/lastobs.py, and compares elements with
the MPC file and the list of reported objects.  known32.py ORBIT"""
import run, sys, json, gzip, pickle, numpy as np
from zs import D0, f, known, orbit
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); B, J = np.array([S['best_bary']]), np.array([S['best_jd']]); T = []
for s, c, k in ((32, 1, 2), (5, 1, 2)):
    fr = known.field(s, c, k); ob = known.tess(s); t = np.linspace(fr['t0'] + .2, fr['t1'] - .2, 9); O = orbit.Orbits(B, J, min(J[0], t[0] + 2457000) - 20, max(J[0], t[-1] + 2457000) + 20); p = [known.unit2sky(O.seen(x + 2457000, ob(x))[0]) for x in t]; T.append(dict(id=f'S{s}', btjd=t.tolist(), ra=[float(q[0][0]) for q in p], dec=[float(q[1][0]) for q in p], sky=False))
json.dump(T, open('known_tracks.json', 'w')); json.dump({'S32 1-2 and S5 1-2': dict(epoch=float(J[0]), state=B[0].tolist())}, open('lastobs_states.json', 'w'))
E_ = {k: float(np.median(v)) for k, v in S['el'].items()}; print('ours', {k: round(v, 3) for k, v in E_.items()}); rows = []
with gzip.open('/home/user/data/mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as fh:
    for l in fh:
        if l.startswith('-----'): break
    for l in fh:
        try: w, O, i, e, a = [float(l[p:q]) for p, q in ((37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]
        except ValueError: continue
        if a > 6: rows.append((l[166:194].strip() or l[:7], l[105], a, e, i, O, w, l[8:13].strip()))
n0 = len(rows); rows += [(r['name'] + ' (reported)', '?', r['a'], r['e'], r['i'], r['node'], r['peri'] if r['peri'] is not None else np.nan, r['H']) for r in json.load(open('/home/user/data/supp.json')) if None not in (r['a'], r['e'], r['i'], r['node'])]; print('orbits', n0, 'reported', len(rows) - n0)
a, e, i, O, w = np.array([r[2:7] for r in rows], float).T; R = np.radians; pole = lambda i, O: np.array([np.sin(R(i)) * np.sin(R(O)), -np.sin(R(i)) * np.cos(R(O)), np.cos(R(i))]); d = np.degrees(np.arccos(np.clip(pole(i, O).T @ pole(E_['i'], E_['node']), -1, 1))); k = np.argsort(d)[:12]; print('nearest orbit planes (angle between poles, deg):'); [print('  %.2f' % d[j], rows[j]) for j in k]
print('planes within 1, 2, 3 deg:', [(int((d < x).sum())) for x in (1, 2, 3)])
