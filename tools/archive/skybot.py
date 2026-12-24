"""Known objects within 0.05 deg (180 arcsec) of each single night, SkyBoT (IMCCE). An empty reply (204) means none. python skybot.py s17|p4 OUT"""
import sys, json, requests, time
nm, out = sys.argv[1:3]; R = []
for p in json.load(open(f'../../results/archive/{nm}_positions.json')):
    if not p.get('use', True): continue
    r = dict(image=p['image'], jd=p['jd_mid'])
    for k in range(6):
        try:
            z = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': p['jd_mid'], '-ra': p['ra'], '-dec': p['dec'], '-rd': .05, '-mime': 'json', '-observer': p['site'], '-output': 'basic', '-filter': 0}, timeout=60)
            if z.status_code == 204: r['found'] = []; r.pop('error', None); break
            if z.ok and z.text.strip().startswith('['): r['found'] = [{a: v.get(a) for a in ('Num', 'Name', 'VMag (mag)', 'd (arcsec)', 'Err (arcsec)')} for v in z.json()]; r.pop('error', None); break
            r['error'] = f'{z.status_code} {z.text[:100]}'
        except (requests.RequestException, ValueError) as e: r['error'] = type(e).__name__
        time.sleep(3 + 2 * k)
    R.append(r); json.dump(R, open(out, 'w'), indent=0); print(r['image'], r.get('error', ''), r.get('found'), flush=True)
