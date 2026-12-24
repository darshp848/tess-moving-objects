"""JPL sb_ident: catalogued small bodies near the fitted orbit at three dates, geocentre."""
import sys, requests; from e7 import *; from astropy.time import Time
for nm in sys.argv[1:]:
    h, S = pickle.load(open(W + f'run/{nm}/stage_4.pkl', 'rb')); C = f.Cloud(S, 100, -400, 2900, h=8.)
    for ts in ('2019-01-20', '2021-01-20', '2026-12-20'):
        ra, de, _, _ = C.middle(Time(ts).mjd); H = ra / 15; hh = int(H); mm = int((H - hh) * 60); ss = ((H - hh) * 60 - mm) * 60; D = abs(de); dd = int(D); dm = int((D - dd) * 60); ds = ((D - dd) * 60 - dm) * 60; s = 'M' if de < 0 else ''
        r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': 'a', 'mpc-code': '500', 'obs-time': ts, 'two-pass': 'true', 'suppress-first-pass': 'true', 'fov-ra-center': f'{hh:02}-{mm:02}-{ss:05.2f}', 'fov-dec-center': f'{s}{dd:02}-{dm:02}-{ds:04.1f}', 'fov-ra-hwidth': .3, 'fov-dec-hwidth': .3}, timeout=100); j = r.json()
        L = j.get('data_second_pass') or j.get('data_first_pass') or []; F_ = j.get('fields_second', j.get('fields_first')); print(nm, ts, round(ra, 4), round(de, 4), r.status_code, 'objects within 0.3 deg:', len(L), F_, str(j)[:200] if not L else ''); [print('   ', x) for x in L if abs(float(x[7]) if len(x) > 7 else 0) < 12][:15]
