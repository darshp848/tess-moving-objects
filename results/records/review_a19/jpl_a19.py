"""Outside reviewer, A19: JPL sb_ident (asteroids and comets, two-pass) at my measured DECam place of 28 Jan 2019 and at my orbit C places of 22 Feb 2021 and 24 Dec 2026 (site 807), half-width 0.25 deg. From review_a24/jpl_a24.py."""
import requests, json, numpy as np, time
from astropy.time import Time
import sys; import own_orbit as oo; oo.EP = 2458530.5
O = json.load(open('orb_a19.json'))['C']; CT = (-70.8065, -30.1697, 2207.)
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
ds = ['2021-02-22T04:00:00', '2026-12-24T07:00:00']; ob = [oo.earth_site(Time(d).mjd, CT) for d in ds]; S = oo.sky(np.array(O['state']), [(float(a), b) for a, b in ob])
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as p: list(p.map(one, [('2019-01-28_03:56:54', '807', 154.56198, -16.49431)] + [(d.replace('T', '_'), '807', float(s[0]), float(s[1])) for d, s in zip(ds, S)]))
