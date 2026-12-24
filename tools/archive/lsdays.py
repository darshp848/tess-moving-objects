"""Every DECam exposure of the Legacy Surveys lists that holds the object: one list query per day at the predicted place. python lsdays.py ORBIT.json OUT.json LAYER Y1 Y2"""
import sys, json, time, numpy as np, eph, ls1
from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); out, layer, a, b = sys.argv[2:6]; T = np.arange(2451544.5 + (float(a) - 2000) * 365.25, 2451544.5 + (float(b) - 2000) * 365.25, 1.) + .7; f = eph.integrate([o['state']], o['epoch'], T[0], T[-1]); ra, de = (v[0] for v in eph.sky(f, T, 'W84'))
t = eph.utc2tdb(T); su = eph.body(10, t) - eph.observer(T); su /= np.linalg.norm(su, axis=1)[:, None]; u = np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]).T; I = np.where(np.degrees(np.arccos((u * su).sum(1))) > 50)[0]; bad = []; res = {}
def one(i):
    try: return i, ls1.listing(ra[i], de[i], layer)
    except Exception: bad.append(int(i)); return i, []
with ThreadPoolExecutor(3) as ex:
    for n, (i, L) in enumerate(ex.map(one, I)):
        for l in L:
            if abs(l[6] + 2400000.5 - T[i]) < 1.0: res[l[0]] = l
        if n % 200 == 0: print(time.strftime('%H:%M:%S'), n, len(I), len(res), 'no answer', len(bad), flush=True)
json.dump(sorted(res.values(), key=lambda l: l[6]), open(out, 'w')); print('done', len(res), 'no answer', len(bad)); [print(l) for l in sorted(res.values(), key=lambda l: l[6])]
