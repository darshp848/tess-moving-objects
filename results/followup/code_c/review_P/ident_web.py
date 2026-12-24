"""JPL small-body identification at the reviewer's measured places on three nights, and an SBDB element query."""
import json, sys, time, requests, numpy as np
from astropy.time import Time
W = '/home/user/work/fu_review/'
M = {m['image']: m for m in json.load(open(W + 'meas.json')) if 'ra' in m}
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'; out = {}
for im in ('c4d_151227_011555', 'c4d_180907_061453', 'c4d_201122_003201'):
    m = M.get(im)
    if m is None: print(im, 'not measured'); continue
    t = Time(m['mjd_header_mid'], format='mjd', scale='utc').strftime('%Y-%m-%d_%H:%M:%S'); ra, de = m['ra'], m['dec']
    hms = '%02d-%02d-%05.2f' % (int(ra / 15), int(ra * 4 % 60), ra * 240 % 60); d = abs(de); dms = ('M' if de < 0 else '') + '%02d-%02d-%04.1f' % (int(d), int(d * 60 % 60), d * 3600 % 60)
    for kind in ('a', 'c'):
        t0 = time.time()
        try:
            r = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': kind, 'mpc-code': 'W84', 'obs-time': t, 'fov-ra-center': hms, 'fov-dec-center': dms, 'fov-ra-hwidth': '0.1', 'fov-dec-hwidth': '0.1', 'two-pass': 'true', 'suppress-first-pass': 'true'}, timeout=(10, 240))
            j = r.json(); rows = j.get('data_second_pass', j.get('data_first_pass')); out[im + '_' + kind] = dict(status=r.status_code, n=j.get('n_second_pass', j.get('n_first_pass')), fields=j.get('fields_second_pass'), rows=rows, msg=j.get('message'), center=[ra, de], time=t)
            print(im, kind, t, hms, dms, 'http', r.status_code, 'n', out[im + '_' + kind]['n'], j.get('message'), '%.0fs' % (time.time() - t0), flush=True)
            for x in rows or []: print('   ', x)
        except Exception as e: out[im + '_' + kind] = dict(error=repr(e)[:200]); print(im, kind, 'error', repr(e)[:200], flush=True)
        json.dump(out, open(W + 'ident_web.json', 'w'), indent=1)
o = json.load(open(W + 'myorbit.json'))['elements_helio_ecl_J2000']
try:
    c = json.dumps({"AND": ["a|RG|%.1f|%.1f" % (o['a'] - 8, o['a'] + 8), "i|RG|%.1f|%.1f" % (o['i'] - 3, o['i'] + 3), "e|RG|%.2f|%.2f" % (o['e'] - 0.1, o['e'] + 0.1)]})
    r = S.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'full_name,a,e,i,om,w,ma,epoch,H', 'sb-cdata': c}, timeout=60).json()
    out['sbdb_elements'] = r; print('SBDB a,e,i box:', r.get('count')); [print('   ', x) for x in r.get('data', [])]
except Exception as e: out['sbdb_elements'] = dict(error=repr(e)[:200]); print('sbdb error', repr(e)[:200])
json.dump(out, open(W + 'ident_web.json', 'w'), indent=1)
