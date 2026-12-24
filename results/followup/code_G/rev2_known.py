"""Reviewer 2: JPL sb_ident at two DECam places (one request at a time) and JPL small-body database by elements. Usage: rev2_known.py out.json"""
import sys, json, time, os, requests
from astropy.time import Time
from astropy.coordinates import Angle
import astropy.units as u
H = {'User-Agent': 'python-requests research-script'}
out = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
if 'sbdb' not in out:
    for kind in ('a', 'c'):
        c = json.dumps({'AND': ['q|RG|13.4|15.4', 'i|RG|39|43']})
        r = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'full_name,pdes,a,e,i,q,om,w,tp,first_obs,last_obs', 'sb-kind': kind, 'sb-cdata': c}, headers=H, timeout=120)
        print('sbdb', kind, r.status_code, r.text[:1500], flush=True); out.setdefault('sbdb', {})[kind] = r.json() if r.status_code == 200 else r.text[:300]
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
P = [(59536.0607, 339.796607, -32.614993), (59881.1614, 348.905681, -34.242807), (58757.0706, 321.269484, -27.573395)]
for t, ra, de in P:
    for kind in ('a', 'c'):
        key = '%.3f %s' % (t, kind)
        if key in out: continue
        ts = Time(t, format='mjd', scale='utc').strftime('%Y-%m-%d_%H:%M:%S')
        r_ = Angle(ra / 15, u.hour).to_string(sep='-', precision=2, pad=True); d_ = Angle(abs(de), u.deg).to_string(sep='-', precision=1, pad=True); d_ = ('M' if de < 0 else '') + d_
        p = {'sb-kind': kind, 'mpc-code': '807', 'obs-time': ts, 'fov-ra-center': r_, 'fov-dec-center': d_, 'fov-ra-hwidth': '0.05', 'fov-dec-hwidth': '0.05', 'two-pass': 'true'}
        res = None
        for k in range(2):
            try:
                r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, headers=H, timeout=330)
                if r.status_code == 200: res = r.json(); break
                err = '%d %s' % (r.status_code, r.text[:200])
            except Exception as e: err = repr(e)[:200]
            print('   retry', key, err, flush=True); time.sleep(20)
        if res is None: print(key, 'FAILED', flush=True); continue
        out[key] = dict(query=p, n_first=res.get('n_first_pass'), n_second=res.get('n_second_pass'), fields=res.get('fields_second'), rows=res.get('data_second_pass') or [])
        json.dump(out, open(sys.argv[1], 'w'), indent=1)
        print(time.strftime('%H:%M:%S', time.gmtime()), key, ts, r_, d_, 'first pass', res.get('n_first_pass'), 'second pass', res.get('n_second_pass'), out[key]['rows'], flush=True)
print('KNOWN DONE')
