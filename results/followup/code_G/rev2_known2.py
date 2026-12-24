"""Reviewer 2: wider JPL element query, and sb_ident at the place of my orbit on later dates (objects found since 2025). Usage: rev2_known2.py out.json"""
import sys, json, time, requests, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_G'); import rev2_orbit as O
from astropy.time import Time
from astropy.coordinates import Angle
import astropy.units as u
H = {'User-Agent': 'python-requests research-script'}; out = {}
s = np.array(json.load(open('/home/user/tess-moving-objects/results/followup/s0028_rev2_orbit.json'))['all']['state']); t0 = 59073.89820168214
for kind in ('a', 'c'):
    c = json.dumps({'AND': ['q|RG|11|18', 'i|RG|36|47']})
    r = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'pdes,a,e,i,q,om,w,tp,first_obs,last_obs', 'sb-kind': kind, 'sb-cdata': c}, headers=H, timeout=120).json()
    out['sbdb ' + kind] = r.get('data'); print('sbdb wide', kind, 'count', r.get('count'))
    for row in r.get('data') or []:
        om, w = float(row[5]), float(row[6]); flag = '  <== node within 15 and peri within 30' if abs(om - 125) < 15 and abs((w - 181 + 180) % 360 - 180) < 30 else ''; print('   ', row, flag)
for iso in ('2025-07-06 08:00:00', '2025-11-20 02:00:00', '2026-10-15 03:00:00'):
    t = Time(iso, scale='utc'); ra, de = O.predict(s, t0, O.prep([[t.mjd, 0, 0, 1, 'c4d']]))[0]
    r_ = Angle(ra / 15, u.hour).to_string(sep='-', precision=2, pad=True); d_ = ('M' if de < 0 else '') + Angle(abs(de), u.deg).to_string(sep='-', precision=1, pad=True)
    for kind in ('a', 'c'):
        p = {'sb-kind': kind, 'mpc-code': '807', 'obs-time': t.strftime('%Y-%m-%d_%H:%M:%S'), 'fov-ra-center': r_, 'fov-dec-center': d_, 'fov-ra-hwidth': '0.1', 'fov-dec-hwidth': '0.1', 'two-pass': 'true'}
        try: res = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, headers=H, timeout=330).json()
        except Exception as e: print(iso, kind, 'FAILED', repr(e)[:100]); continue
        out[iso + ' ' + kind] = dict(query=p, n_first=res.get('n_first_pass'), n_second=res.get('n_second_pass'), rows=res.get('data_second_pass') or [])
        print(iso, kind, 'place %.4f %.4f' % (ra, de), 'first pass', res.get('n_first_pass'), 'second pass', res.get('n_second_pass'), res.get('data_second_pass') or [], flush=True)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
