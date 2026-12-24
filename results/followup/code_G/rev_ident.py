"""Reviewer: JPL sb_ident at measured places (known small bodies inside 0.05 x 0.05 deg half-widths, seen from Cerro Tololo, 807).
One request at a time. Usage: rev_ident.py out.json"""
import sys, json, time, os, requests
from astropy.time import Time
from astropy.coordinates import Angle
import astropy.units as u
P = [('p1', 58640.367917, 293.816377, -38.594054), ('p1', 59861.116146, 299.402531, -38.40748), ('p1', 58312.165868, 290.010837, -38.829492),
     ('p2', 58657.373809, 292.623275, -39.26157), ('p2', 59478.107735, 296.30784, -38.330854), ('p2', 60488.353308, 307.117573, -36.371256), ('p2', 58620.316354, 293.504565, -38.945154)]
out = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
for kind in ('a', 'c'):
    for o, t, ra, de in P:
        key = '%s %.3f %s' % (o, t, kind)
        if key in out: continue
        ts = Time(t, format='mjd', scale='utc').strftime('%Y-%m-%d_%H:%M:%S')
        r_ = Angle(ra / 15, u.hour).to_string(sep='-', precision=2, pad=True); d_ = Angle(abs(de), u.deg).to_string(sep='-', precision=1, pad=True); d_ = ('M' if de < 0 else '') + d_
        p = {'sb-kind': kind, 'mpc-code': '807', 'obs-time': ts, 'fov-ra-center': r_, 'fov-dec-center': d_, 'fov-ra-hwidth': '0.05', 'fov-dec-hwidth': '0.05', 'two-pass': 'true'}
        res = None
        for k in range(3):
            try:
                r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, headers={'User-Agent': 'python-requests research-script'}, timeout=330)
                if r.status_code == 200: res = r.json(); break
                err = '%d %s' % (r.status_code, r.text[:200])
            except Exception as e: err = repr(e)[:200]
            print('   retry', key, err, flush=True); time.sleep(30)
        if res is None: print(key, 'FAILED'); continue
        rows = res.get('data_second_pass') or []; out_keys = sorted(res.keys())
        out[key] = dict(query=p, n_first=res.get('n_first_pass'), n_second=res.get('n_second_pass'), fields=res.get('fields_second'), rows=rows, keys=out_keys)
        json.dump(out, open(sys.argv[1], 'w'), indent=1)
        print(time.strftime('%H:%M:%S', time.gmtime()), key, ts, r_, d_, 'first pass', res.get('n_first_pass'), 'second pass', res.get('n_second_pass'), flush=True)
        for row in rows: print('     ', row, flush=True)
