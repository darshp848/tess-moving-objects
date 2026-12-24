"""Known objects at each single night (JPL Small-Body Identification, box +-0.03 deg, two passes). python sbident.py s17|p4 OUT"""
import sys, json, requests, time, os, numpy as np
nm, out = sys.argv[1:3]; P = [p for p in json.load(open(f'../../results/archive/{nm}_positions.json')) if p.get('use', True)]; R = json.load(open(out)) if os.path.exists(out) else []
f = lambda v, neg: ('M' if v < 0 and neg else '') + '%02d-%02d-%05.2f' % (abs(v) // 1, abs(v) * 60 % 60 // 1, abs(v) * 3600 % 60)
for p in P:
    if any(r['image'] == p['image'] and 'n' in r for r in R): continue
    c = .03 / np.cos(np.radians(p['dec'])); q = {'mpc-code': p['site'], 'obs-time': '%.6f' % p['jd_mid'], 'fov-ra-lim': f((p['ra'] - c) / 15, 0) + ',' + f((p['ra'] + c) / 15, 0), 'fov-dec-lim': f(p['dec'] - .03, 1) + ',' + f(p['dec'] + .03, 1), 'two-pass': 'true', 'suppress-first-pass': 'true', 'sb-kind': 'a'}; t = time.time(); r = dict(image=p['image'])
    for k in range(3):
        try:
            z = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=170); j = z.json()
            if z.ok and 'n_second_pass' in j: r.update(n=j['n_second_pass'], found=[x[:8] for x in j.get('data_second_pass', [])]); break
            r['error'] = str(j)[:200]
        except (requests.RequestException, ValueError) as e: r['error'] = type(e).__name__
        time.sleep(3)
    R.append(r); json.dump(R, open(out, 'w'), indent=0); print(r, round(time.time() - t), flush=True)
