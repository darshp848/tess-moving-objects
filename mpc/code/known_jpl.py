"""JPL small-body identification (sb_ident) once per night at the listed place, 0.2 x 0.2 deg box. Appends to /tmp/w/known/jpl.jsonl. Resumable."""
import csv, json, os, requests, time, numpy as np; from concurrent.futures import ThreadPoolExecutor
O = '/tmp/w/known/jpl.jsonl'; have = {json.loads(l)['key'] for l in open(O)} if os.path.exists(O) else set(); J = []
def sexa(ra, de):
    h = ra / 15; m = (h % 1) * 60; a = abs(de); n = (a % 1) * 60; return '%02d-%02d-%05.2f' % (int(h), int(m), (m % 1) * 60), ('M' if de < 0 else '') + '%02d-%02d-%04.1f' % (int(a), int(n), (n % 1) * 60)
for obj in ('A13', 'A14', 'A2'):
    for r in csv.DictReader(open(f'mpc/inputs/{obj}_exposures.csv')):
        k = f"{obj} {r['approx_utc'][:10]}"
        if k not in have: have.add(k); J.append((k, r))
def one(a):
    k, r = a; x, y = sexa(float(r['ra_approx']), float(r['dec_approx'])); q = {'mpc-code': r['stn'], 'obs-time': r['approx_utc'].replace(' ', '_') + ':00', 'fov-ra-center': x, 'fov-dec-center': y, 'fov-ra-hwidth': .1, 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}; t = time.time()
    try: j = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=(15, 290)).json()
    except Exception as e: j = {'error': type(e).__name__}
    L = [[float(v[4]) if 0 else v] for v in (j.get('data_second_pass') or [])]; open(O, 'a').write(json.dumps(dict(key=k, stn=r['stn'], utc=r['approx_utc'], n=j.get('n_second_pass'), error=j.get('error') or j.get('message'), fields=j.get('fields_second'), rows=[v[0] for v in L], sec=round(time.time() - t))) + '\n')
with ThreadPoolExecutor(3) as p: list(p.map(one, J))
