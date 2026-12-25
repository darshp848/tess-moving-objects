"""Reviewer test 4c: JPL Horizons places of a named object at the times of the ground places, with its 3-sigma error (quantity 36), seen from Cerro Tololo.
horizons.py 'DES' OBS.json"""
import sys, json, requests, numpy as np
des, obs = sys.argv[1], sorted(json.load(open(sys.argv[2]))); tl = ' '.join('%.6f' % (o[0] + 2400000.5) for o in obs)
t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND="'DES=%s;'" % des, EPHEM_TYPE="'OBSERVER'", CENTER="'W84'", TLIST="'%s'" % tl, QUANTITIES="'1,3,9,19,20,36'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", CSV_FORMAT="'YES'", OBJ_DATA="'YES'"), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=50).text
for l in t.split('\n'):
    if any(k in l for k in ('EPOCH=', ' A= ', ' EC= ', 'data arc', '# obs', 'Target body', 'condition code', 'Solution', 'No matches', 'Rec #')): print('  ', l[:150])
if '$$SOE' not in t: print(t[-600:]); sys.exit()
print(t.split('$$SOE')[0].strip().split('\n')[-2][:300])
for l, o in zip(t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'), obs):
    v = [x.strip() for x in l.split(',')]; ra, de = float(v[3]), float(v[4]); print('  %s JPL %.5f %.5f; our place minus JPL: %.0f E %.0f N arcsec; rest:' % (v[0], ra, de, (o[1] - ra) * np.cos(np.radians(de)) * 3600, (o[2] - de) * 3600), v[5:])
