"""Reviewer 2: JPL Horizons place of a named object at given dates (geocentre) against the place of my orbit. Usage: rev2_near.py 'NAME' mjd1 mjd2 ..."""
import sys, json, re, requests, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_G'); import rev2_orbit as O
from astropy.time import Time
s = np.array(json.load(open('/home/user/tess-moving-objects/results/followup/s0028_rev2_orbit.json'))['all']['state']); t0 = 59073.89820168214
for m in map(float, sys.argv[2:]):
    P = O.prep([[m, 0, 0, 1, 'c4d']]); a, d = O.predict(s, t0, P)[0]
    q = dict(format='json', COMMAND="'DES=%s;'" % sys.argv[1], EPHEM_TYPE="'OBSERVER'", CENTER="'807'", QUANTITIES="'1,9,20'", TLIST="'%.5f'" % (m + 2400000.5), ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", OBJ_DATA="'NO'")
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers={'User-Agent': 'python-requests research-script'}, timeout=120).json()['result']
    b = r.split('$$SOE')[1].split('$$EOE')[0].strip() if '$$SOE' in r else r[-600:]
    print(Time(m, format='mjd').iso[:16], 'my orbit RA %.4f Dec %.4f | Horizons %s:' % (a, d, sys.argv[1]), b)
    try:
        f = [x.strip() for x in b.split(',')]; ra, de = float(f[3]), float(f[4]); print('    separation %.2f deg' % np.degrees(np.arccos(np.sin(np.radians(d)) * np.sin(np.radians(de)) + np.cos(np.radians(d)) * np.cos(np.radians(de)) * np.cos(np.radians(a - ra)))))
    except Exception as e: print('   parse', e)
