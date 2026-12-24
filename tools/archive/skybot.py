"""Known objects near each single night (SkyBoT, IMCCE). python skybot.py s17|p4 RADIUS_ARCSEC OUT.json"""
import sys, json, requests, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
nm, rad, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; P = json.load(open(f'../../results/archive/{nm}_positions.json'))
def one(p):
    for k in range(4):
        try:
            r = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': f"{p['jd_mid']:.6f}", '-ra': f"{p['ra']:.6f}", '-dec': f"{p['dec']:.6f}", '-rd': rad / 3600, '-mime': 'json', '-output': 'basic', '-observer': p['site'], '-filter': 0,}, timeout=90)
            if r.status_code == 200:
                try: v = r.json()
                except ValueError: v = r.text.strip()[:200]
                return dict(image=p['image'], site=p['site'], jd=p['jd_mid'], found=v)
            e = r.status_code, r.text[:100]
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(3 + 3 * k)
    return dict(image=p['image'], error=str(e))
with ThreadPoolExecutor(2) as ex: R = list(ex.map(one, P))
json.dump(R, open(out, 'w'), indent=0)
for r in R:
    f = r.get("found") or []; print(r['image'], r.get('error', ''), f if isinstance(f, str) else [(v.get('Name'), v.get('Mv') or v.get('VMag (mag)'), v.get('d') or v.get('d (arcsec)')) for v in f][:4])
