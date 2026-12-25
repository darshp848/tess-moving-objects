"""Places of a known object from JPL Horizons (Cerro Tololo) against the sources that passed. jplcheck.py KNO 'designation;'"""
import sys, os, json, re, numpy as np, requests
no, des = sys.argv[1:3]; J = json.load(open(f"{os.environ['OPEN_WORK']}/dec/{no}.json"))
for e in J['exposures']:
    m = e['sources'][0]['mjd'] if e['sources'] else None
    if m is None: continue
    t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND=f"'{des}'", EPHEM_TYPE="'OBSERVER'", CENTER="'W84'", TLIST=f"'{m+2400000.5:.6f}'", QUANTITIES="'1,3,9'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", CSV_FORMAT="'YES'"), timeout=60).text
    if '$$SOE' not in t: print(t[-300:]); break
    v = t.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); ra, de = float(v[3]), float(v[4]); d = lambda o: np.hypot((o['ra'] - ra) * np.cos(np.radians(de)), o['dec'] - de) * 3600
    near = min(e['sources'], key=d); print(no, e['image'][:20], e['filt'], 'JPL %.5f %.5f' % (ra, de), v[5:], 'nearest source %.2f" S/N %s' % (d(near), near['sn']), 'passed' if near in e['pass'] else 'NOT PASSED ' + str({k: near.get(k) for k in ('width', 'ratio', 'magpk', 'other')}), 'other passes', len([o for o in e['pass'] if d(o) > 1]))
