import json, requests, time, numpy as np
P = json.load(open('/home/user/data/fu/review_s6/misc/places.json')); from astropy.time import Time
S = requests.Session(); S.headers['User-Agent'] = 'research-client/1.0'
def fmt(v, sign=False):
    s = 'M' if (sign and v < 0) else ''; v = abs(v); a = int(v); b = int((v - a) * 60); c = ((v - a) * 60 - b) * 60; return f'{s}{a:02d}-{b:02d}-{c:05.2f}'
for d, m, ra, de, dl, hr in P:
    if m < 58400: continue
    t = Time(m, format='mjd').strftime('%Y-%m-%d_%H:%M:%S')
    for kind in 'ac':
        for k in range(3):
            try:
                r = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': kind, 'mpc-code': '500', 'obs-time': t, 'fov-ra-center': fmt(ra / 15), 'fov-dec-center': fmt(de, True), 'fov-ra-hwidth': 0.2, 'fov-dec-hwidth': 0.2, 'two-pass': 'true', 'mag-required': 'false', 'req-elem': 'false'}, timeout=120); j = r.json(); break
            except Exception as e: j = dict(error=repr(e)); time.sleep(3)
        f = j.get('fields_second') or j.get('fields_first'); rows = j.get('data_second_pass') or j.get('data_first_pass') or []
        print(d, kind, 'n', j.get('n_second_pass', j.get('n_first_pass')), j.get('error', j.get('message', '')), [(x[0].strip(), x[1], x[2], x[-2] if len(x) > 6 else '') for x in rows][:12], flush=True)
        if rows and d.startswith('2019-01-11'): print('   fields', f)
