"""Known objects against a fitted orbit: elements, and places (two-body) on several dates.  known33.py ORBIT"""
import run, sys, gzip, json, pickle, numpy as np
from zs import D0, f, orbit, known
from astropy.time import Time
S = pickle.load(open(D0 / sys.argv[1], 'rb'))[1]; q = orbit.pack(S['frame'], S['best'], np.zeros(1)); el = {k: float(v[0]) for k, v in q['el'].items()}; print('ours', {k: round(v, 3) for k, v in el.items()}); rows = []; Dg = '0123456789ABCDEFGHIJKLMNOPQRSTUV'
with gzip.open('/home/user/data/mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as g:
    for l in g:
        if l.startswith('-----'): break
    for l in g:
        try: M, w, Om, i, e, a = [float(l[p:r]) for p, r in ((26, 35), (37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]
        except ValueError: continue
        if a * (1 + e) < 8: continue
        y = {'I': 18, 'J': 19, 'K': 20}[l[20]]; jd = (np.datetime64(f'{y}{l[21:23]}-{Dg.index(l[23]):02}-{Dg.index(l[24]):02}') - np.datetime64('2000-01-01')).astype(int) + 2451544.5; rows.append((l[166:194].strip() or l[:7], l[105], a, e, i, Om, w, M, jd, l[8:13].strip()))
nm = len(rows)
for r in json.load(open('/home/user/data/supp.json')):
    if None not in (r['a'], r['e'], r['i'], r['node'], r['peri']): rows.append((r['name'] + ' (reported)', '?', r['a'], r['e'], r['i'], r['node'], r['peri'], r['M'] if r['M'] is not None and r['epoch'] else np.nan, r['epoch'] or 0, r['H']))
A = np.array([r[2:9] for r in rows], float); d = lambda x, y: (x - y + 180) % 360 - 180; print('MPC orbits with aphelion beyond 8 au', nm, 'reported', len(rows) - nm)
n1 = lambda i, o: np.array([np.sin(np.radians(i)) * np.sin(np.radians(o)), -np.sin(np.radians(i)) * np.cos(np.radians(o)), np.cos(np.radians(i))]); pl = np.degrees(np.arccos(np.clip(n1(el['i'], el['node']) @ n1(A[:, 2], A[:, 3]), -1, 1))); print('orbit planes within 1.5 deg and a within 30%:'); [print('  %.2f deg' % pl[k], rows[k]) for k in np.argsort(pl) if pl[k] < 1.5 and abs(A[k, 0] / el['a'] - 1) < .3]
R = np.radians; ok = np.isfinite(A[:, 5]) & (A[:, 1] < 1); B = A[ok]; nn = [rows[k] for k in np.where(ok)[0]]; C = f.Cloud(dict(S, chain=S['best'], chain_z=np.zeros(1)), 1, -2300, 2200, h=8.)
for dt in ('2015-01-15', '2018-12-28', '2020-12-30', '2021-12-15', '2024-01-15', '2026-12-20'):
    t = Time(dt); T = t.tdb.jd; s_ = known.sun_state(T)[0][0]; ob = (known.eph()[0, 3].compute(T) + known.eph()[3, 399].compute(T)) / known.AU; p, v = known.kepler_state(B[:, 0] * (1 - B[:, 1]), B[:, 1], R(B[:, 5]) + np.sqrt(known.GMS / B[:, 0]**3) * (T - B[:, 6]), R(B[:, 2]), R(B[:, 3]), R(B[:, 4])); X = p + s_[:, None] - ob[:, None]; dl = np.linalg.norm(X, axis=0); u0 = C.at(t.mjd)[:, 0]; sp = np.degrees(np.arccos(np.clip(u0 @ (X / dl), -1, 1))); ra, de = known.unit2sky(u0); print(dt, 'ours %.4f %.4f' % (ra, de), 'nearest', [(nn[k][0], nn[k][1], nn[k][9], round(float(sp[k]), 2), 'a %.1f i %.1f d %.1f' % (B[k, 0], B[k, 2], dl[k])) for k in np.argsort(sp)[:4]])
