import sys, json, os, time, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
L = json.load(open(sys.argv[1])); D = sys.argv[2]; os.makedirs(D, exist_ok=True)
S = requests.Session(); S.headers['User-Agent'] = 'research-client/1.0'
def get(r):
    f = f"{D}/{r['name']}.fits"
    if os.path.exists(f) and os.path.getsize(f) > 20000: return 1
    if not (r['seeing'] < 4 and r['maglim'] > 19.5): return 0
    ra = np.array(r['ra']); de = np.array(r['dec']); c = (ra.min() + ra.max()) / 2, (de.min() + de.max()) / 2; W = (ra.max() - ra.min()) * np.cos(np.radians(c[1])) * 3600 + 250; H = (de.max() - de.min()) * 3600 + 250
    for k in range(4):
        try:
            q = S.get(r['url'], params=dict(center=f'{c[0]:.5f},{c[1]:.5f}', size=f'{W:.0f},{H:.0f}arcsec', gzip='false'), timeout=(15, 120))
            if q.ok and q.content[:6] == b'SIMPLE': open(f + '.part', 'wb').write(q.content); os.replace(f + '.part', f); return 1
            if q.status_code in (400, 404, 500): 
                if k >= 1: return -1
        except requests.RequestException: pass
        time.sleep(3 + 3 * k)
    return -1
with ThreadPoolExecutor(4) as p:
    R = []
    for i, v in enumerate(p.map(get, L)):
        R.append(v)
        if i % 20 == 19: print(i + 1, 'of', len(L), 'ok', R.count(1), 'failed', R.count(-1), flush=True)
print('done', len(L), 'ok', R.count(1), 'skipped', R.count(0), 'failed', R.count(-1), [r['name'] for r, v in zip(L, R) if v == -1][:5])
