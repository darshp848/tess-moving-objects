"""Fetch cutouts of the processed CFHT MegaPrime 'p' files from CADC (public, no login): SODA cutout service, circle of 0.11 deg
around the rounded place. At most 4 requests at once, generic client name."""
import os, json, time, requests
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
D = '/home/user/work-r/cfht2/dl/'; UA = {'User-Agent': 'astro-research-client/1.0'}
IM = json.load(open(HERE + 'images.json'))
def one(r):
    fn = D + r['obs'] + 'p_cut.fits'
    if os.path.exists(fn): return r['obs'], os.path.getsize(fn), 'have'
    e = None
    for k in range(4):
        try:
            q = requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', params=dict(ID=f"cadc:CFHT/{r['obs']}p.fits.fz", CIRCLE=f"{r['ra']:.5f} {r['dec']:.5f} 0.11"), headers=UA, timeout=(15, 300))
            if q.ok and len(q.content) > 10000:
                open(fn + '.part', 'wb').write(q.content); os.rename(fn + '.part', fn); return r['obs'], len(q.content), 'ok'
            e = f'{q.status_code} {q.text[:120]}'
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(5 * (k + 1))
    return r['obs'], 0, e
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(one, IM): print(*x, flush=True)
