"""Pick a known TNO as faint as peak 4 (V 22.3 to 22.8 from JPL) for the Pan-STARRS depth check. No pixels."""
import json, time, re, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
W = '/home/user/work-r/peak4/'; J = json.load(open(W + 't/tno.json')); S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
def one(r):
    q = dict(format='text', COMMAND=f"'DES={r[0]};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'F51'", START_TIME="'2010-06-01'", STOP_TIME="'2014-12-01'", STEP_SIZE="'90d'", QUANTITIES="'1,9,23,33'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'")
    for k in range(4):
        try:
            t = S.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=(10, 60)).text
            if '$$SOE' in t:
                rows = [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
                a = np.array([[float(c[3]), float(c[4]), float(c[5]), float(c[10]), float(c[9])] for c in rows]); return r, a      # ra, dec, V, gal lat, gal lon
        except (requests.RequestException, ValueError, IndexError): pass
        time.sleep(2 + 2 * k)
    return r, None
out = []
with ThreadPoolExecutor(4) as ex:
    for r, a in ex.map(one, J['data']):
        if a is None: continue
        out.append(dict(des=r[0], name=r[1].strip(), H=float(r[2]), a=float(r[3]), V=float(np.median(a[:, 2])), dec=float(np.median(a[:, 1])), ra=float(np.median(a[:, 0])), b=float(np.median(a[:, 3]))))
json.dump(out, open(W + 'tno_pick.json', 'w')); ok = [o for o in out if 22.3 <= o['V'] <= 22.8 and o['dec'] > -25]; print(len(out), 'answered;', len(ok), 'with V 22.3-22.8 and Dec > -25')
for o in sorted(ok, key=lambda o: abs(o['b'])): print(o)
