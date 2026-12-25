"""Get SDSS DR17 frames: getsdss.py OUTDIR run-camcol-field-band ... (2 at a time, retries)."""
import sys, os, bz2, time, requests
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; B = 'https://data.sdss.org/sas/dr17/eboss/photoObj/frames/301'
def get(n):
    f = f'{O}/sdss-{n}.fits'
    if os.path.exists(f): return n, 'have'
    r, c, k, b = n.split('-'); u = f'{B}/{r}/{c}/frame-{b}-{int(r):06d}-{c}-{int(k):04d}.fits.bz2'; e = ''
    for i in range(7):
        try:
            q = requests.get(u, headers={'User-Agent': 'astro-research-client/1.0'}, timeout=(10, 90))
            if q.status_code == 200: open(f + '.part', 'wb').write(bz2.decompress(q.content)); os.replace(f + '.part', f); return n, 'ok'
            e = q.status_code
            if e in (401, 403, 404): break
        except Exception as x: e = repr(x)[:80]
        time.sleep(2 * (i + 1))
    return n, e
with ThreadPoolExecutor(3) as p:
    for r in p.map(get, sys.argv[2:]): print(*r, flush=True)
