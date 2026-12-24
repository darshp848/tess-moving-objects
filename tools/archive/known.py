"""Known objects: JPL SBDB by elements, and JPL small-body identification around measured places. python known.py"""
import json, numpy as np, ls1
R = '../../results/archive/'
from urllib.parse import quote
r = ls1.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=full_name,a,e,i,om,w,q,H,first_obs,last_obs,data_arc&sb-cdata=' + quote('{"AND":["a|RG|30|37","i|RG|36|41"]}')).json(); print('SBDB a 30-37, i 36-41:', r.get('count'), r.get('signature')); [print('  ', x) for x in (r.get('data') or [])]
P = json.load(open(R + 's17_positions.json')); out = []
from astropy.time import Time
for p in P:
    ra, de = p['ra'], p['dec']; h = ra / 15; f = lambda v: f"{int(v):02d}-{int(v * 60 % 60):02d}-{(v * 3600 % 60):05.2f}"; t = Time(p['jd_mid'], format='jd').strftime('%Y-%m-%d_%H:%M:%S')
    q = f"https://ssd-api.jpl.nasa.gov/sb_ident.api?mpc-code={p['site']}&obs-time={t}&fov-ra-center={f(h)}&fov-dec-center={f(de)}&fov-ra-hwidth=0.05&fov-dec-hwidth=0.05&two-pass=true&suppress-first-pass=true"
    try: j = ls1.get(q, tries=3, timeout=60).json(); n = j.get('n_second_pass', 0); L = [(x[0], x[3], x[4], x[5], x[6]) for x in j.get('data_second_pass', [])]; print(p['image'], t, 'known objects within 3 arcmin:', n, L[:6]); out.append(dict(image=p['image'], n=n, data=j.get('data_second_pass'), fields=j.get('fields_second')))
    except Exception as e: print(p['image'], 'no answer', str(e)[:100])
json.dump(out, open(R + 's17_known.json', 'w'))
