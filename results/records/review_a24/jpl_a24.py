"""Outside reviewer, A24: JPL sb_ident at my measured DECam places (site 807, mid-exposure UTC), half-width 0.25 deg. From review_n1/jpl_ident.py."""

import requests, json, numpy as np, time
def sexa(ra, de):
    h = ra / 15; m = (h % 1) * 60; a = abs(de); n = (a % 1) * 60
    return '%02d-%02d-%05.2f' % (int(h), int(m), (m % 1) * 60), ('M' if de < 0 else '') + '%02d-%02d-%04.1f' % (int(a), int(n), (n % 1) * 60)
def one(arg):
    dt, code, ra, de = arg; a, b = sexa(ra, de); q = {'mpc-code': code, 'obs-time': dt, 'fov-ra-center': a, 'fov-dec-center': b, 'fov-ra-hwidth': .25, 'fov-dec-hwidth': .25, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}; t0 = time.time()
    for k in range(2):
        try: j = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=(15, 290), headers={'User-Agent': 'python-requests'}).json(); break
        except Exception as e: j = dict(error=type(e).__name__)
    L = j.get('data_second_pass') or []; F = j.get('fields_second', []); o = ['%s site %s place %.5f %+.5f | objects in the 0.5 x 0.5 deg box: %s | %.0f s | %s' % (dt, code, ra, de, j.get('n_second_pass', j.get('error', j.get('message'))), time.time() - t0, str({k: v for k, v in j.items() if k not in ('data_second_pass', 'fields_second')})[:300])]
    if L:
        ir, idd = [next(i for i, f in enumerate(F) if s in f) for s in ('Dist. from center RA', 'Dist. from center Dec')]; vr, vd = [next((i for i, f in enumerate(F) if s in f), None) for s in ('RA rate', 'Dec rate')]
        fl = lambda s: float(str(s).replace('E', 'e')); L.sort(key=lambda v: np.hypot(fl(v[ir]), fl(v[idd]))); o.append('   fields %s' % F)
        o += ['   nearest: %s' % v for v in L[:5]]; o.append('   slower than 15 arcsec/h: %s' % [v for v in L if vr is not None and np.hypot(fl(v[vr]), fl(v[vd])) < 15])
    print('\n'.join(o), flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as p: list(p.map(one, (('2018-09-15_04:56:59', '807', 321.18971, -43.53690), ('2023-07-17_09:31:07', '807', 348.71839, -23.48379), ('2016-09-22_23:54:18', '807', 309.61034, -48.18473))))
