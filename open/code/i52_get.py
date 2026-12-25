"""Cut-outs of one Mt Lemmon night (service CATCH). i52_get.py LIST.json NIGHT DIR SIZE_arcmin"""
import sys, os, json, time, requests, numpy as np; from concurrent.futures import ThreadPoolExecutor
L = [o for o in json.load(open(sys.argv[1])) if o['utc'].startswith(sys.argv[2])]; D = sys.argv[3]; os.makedirs(D, exist_ok=True); r0, d0 = np.mean([o['ra'] for o in L]), np.mean([o['dec'] for o in L])
def g(o):
    f = f"{D}/{o['product'].split(':')[-1]}.fits"
    for k in range(5):
        if os.path.exists(f): return 1
        try:
            z = requests.get(o['cutout'], params=dict(ra=f'{r0:.5f}', dec=f'{d0:.5f}', size=sys.argv[4] + 'arcmin', format='fits'), timeout=90)
            if z.ok and z.content[:6] == b'SIMPLE': open(f, 'wb').write(z.content); return 1
        except requests.RequestException: pass
        time.sleep(3 + 5 * k)
    return 0
with ThreadPoolExecutor(3) as ex: print(sum(ex.map(g, L)), 'of', len(L), r0, d0)
