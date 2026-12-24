"""Known objects near each single night, SkyBoT (IMCCE). The circle is wide (0.6 deg) on purpose: it should always hold known asteroids, so a wrong empty reply shows. python skybot.py s17|p4 OUT"""
import sys, json, requests, time
nm, out = sys.argv[1:3]; R = []
def ask(p, rd):
    e = ''
    for k in range(7):
        try:
            z = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': p['jd_mid'], '-ra': p['ra'], '-dec': p['dec'], '-rd': rd, '-mime': 'json', '-observer': p['site'], '-output': 'basic', '-filter': 0}, timeout=90)
            if z.ok and z.text.strip().startswith('['):
                L = [{a: v.get(a) for a in ('Num', 'Name', 'VMag (mag)', 'd (arcsec)', 'Err (arcsec)')} for v in z.json()]
                if L: return sorted(L, key=lambda v: float(v['d (arcsec)'])), ''
            e = f'{z.status_code} {z.text[:80]!r}'
        except (requests.RequestException, ValueError) as x: e = type(x).__name__
        time.sleep(4 + 3 * k)
    return None, e
for p in json.load(open(f'../../results/archive/{nm}_positions.json')):
    if not p.get('use', True): continue
    L, e = ask(p, .6); r = dict(image=p['image'], jd=p['jd_mid'], error=e, n_in_0p6deg=len(L) if L else None, within_180arcsec=[v for v in L if float(v['d (arcsec)']) < 180] if L else None, nearest=L[0] if L else None); R.append(r); json.dump(R, open(out, 'w'), indent=0); print(r['image'], e, 'known objects in 0.6 deg:', r['n_in_0p6deg'], 'within 180":', r['within_180arcsec'], 'nearest:', L and (L[0]['Name'], L[0]['d (arcsec)'], L[0]['VMag (mag)']), flush=True)
