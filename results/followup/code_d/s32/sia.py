"""Data Lab image list at places along the path (all DECam exposures whose CCD holds the place), kept when taken within STEP/2 days of the date. Names only.
sia.py ORBIT day0 day1 step"""
import run, sys, re, json, pickle, numpy as np
from concurrent.futures import ThreadPoolExecutor
from zs import D0, f
from astropy.time import Time
import archives as A
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); lo, hi, st = map(float, sys.argv[2:5]); C = f.Cloud(S, 400, lo - 30, hi + 30, h=8.); m0 = C.T0 - 2400000.5
def one(d):
    ra, de, L, W = C.middle(m0 + d, 'decam')
    try: t = A.get('https://datalab.noirlab.edu/sia/calibrated_all', dict(POS=f'{ra:.6f},{de:.6f}', SIZE='0.03'), timeout=100).text
    except Exception as e: return d, None
    o = {}; print(d, round(ra, 3), round(de, 3), len(t), t.count('siaRef'), flush=True) if '-v' in sys.argv else None
    for ref, e in set(re.findall(r'siaRef=([\w.-]+?)\.fits[\w.]*&(?:amp;)?extn=(\d+)', t)):
        g = re.match(r'(\w+?)_(\d{6})_(\d{6})_(\w+?)_(\w+)', ref)
        if not g or g[4] != 'ooi': continue
        x = Time(f'20{g[2][:2]}-{g[2][2:4]}-{g[2][4:]}T{g[3][:2]}:{g[3][2:4]}:{g[3][4:]}').mjd - m0
        if abs(x - d) <= st / 2 + .6: o[ref] = (round(x, 3), int(e))
    return d, o
out = {}; bad = []
with ThreadPoolExecutor(4) as p:
    for d, o in p.map(one, np.arange(lo + st / 2, hi, st)):
        if o is None: bad.append(float(d))
        else: out |= o
print('no answer', bad); [print(k, *v) for k, v in sorted(out.items(), key=lambda t: t[1][0])]; json.dump(out, open(D0 / f'sia_{lo:g}_{hi:g}.json', 'w'))
