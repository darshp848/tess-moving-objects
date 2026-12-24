"""SkyBoT cone (0.15 deg) once per night at the listed place, observer = station. -> /tmp/w/known/skybot.json. Test: numbered asteroids it lists."""
import csv, json, requests, numpy as np, time; from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time
J, have = [], set()
for o in ('A13', 'A14', 'A2'):
    for r in csv.DictReader(open(f'mpc/inputs/{o}_exposures.csv')):
        k = f"{o} {r['approx_utc'][:10]}"
        if k not in have: have.add(k); J.append((k, r))
def one(a):
    k, r = a; e = ''
    for t in range(3):
        try:
            x = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': '%.6f' % Time(r['approx_utc'], scale='utc').jd, '-ra': r['ra_approx'], '-dec': r['dec_approx'].lstrip('+'), '-rd': '0.15', '-mime': 'text', '-output': 'basic', '-observer': r['stn'], '-from': 'python'}, timeout=18)
            if x.ok and 'Flag' in x.text: L = [[v.strip() for v in l.split('|')] for l in x.text.split('\n') if l and l[0] != '#' and l.count('|') > 6]; L.sort(key=lambda v: float(v[7])); return dict(key=k, stn=r['stn'], flag=x.text[:9], n=len(L), nearest=[(v[0], v[1], v[4], v[5], v[7]) for v in L[:2]])
            e = x.text[:80]
        except Exception as q: e = type(q).__name__
        time.sleep(2)
    return dict(key=k, error=e)
R = []
with ThreadPoolExecutor(3) as p:
    for r in p.map(one, J): R.append(r); print(r, flush=True)
json.dump(R, open('/tmp/w/known/skybot.json', 'w'))
