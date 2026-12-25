"""Get chips and Gaia tables. At most 2 requests at a time to one host."""
import sys, os, json, gzip, time, io, threading
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.abspath(__file__)); H = {'User-Agent': 'astro-research-client/1.0'}
def chip(n, tries=6):
    for k, u in (('image', 'image-data'), ('dq', 'dq-data')):
        f = B + '/img/%s.%s.fits' % (n, k)
        if os.path.exists(f): continue
        for t in range(tries):
            try:
                r = requests.get('https://www.legacysurvey.org/viewer/%s/ls-dr11/%s' % (u, n), headers=H, timeout=120)
                if r.status_code == 200:
                    c = r.content
                    if c[:2] == b'\x1f\x8b': c = gzip.decompress(c)
                    if c[:6] == b'SIMPLE':
                        open(f + '.part', 'wb').write(c); os.replace(f + '.part', f); print(n, k, len(c), flush=True); break
                print(n, k, 'status', r.status_code, len(r.content), r.content[:80], flush=True)
                if r.status_code in (401, 403, 404): return False
            except Exception as ex: print(n, k, repr(ex)[:120], flush=True)
            time.sleep(4 * 2 ** t if t < 4 else 60)
        if not os.path.exists(f): return False
    return True
def gaia(ra, dec):
    f = B + '/gaia/%.4f_%.4f_0.2.npy' % (ra, dec)
    if os.path.exists(f): return True
    q = "SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE phot_g_mean_mag BETWEEN 15 AND 20.8 AND pmra IS NOT NULL AND 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.5f,%.5f,0.2))" % (ra, dec)
    for t in range(12):
        try:
            r = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), headers=H, timeout=120)
            if r.status_code == 200 and r.text.startswith('ra'):
                a = np.genfromtxt(io.StringIO(r.text), delimiter=',', skip_header=1); np.save(f, a); print('gaia', ra, dec, a.shape, flush=True); return True
            print('gaia status', r.status_code, flush=True)
        except Exception as ex: print('gaia', repr(ex)[:120], flush=True)
        time.sleep(min(5 * 2 ** t, 40))
    return False
if __name__ == '__main__':
    L = json.load(open(B + '/list.json')); names = sorted({e['name'] for e in L})
    cen = {n: (np.mean([e['ra'] for e in L if e['name'] == n]), np.mean([e['dec'] for e in L if e['name'] == n])) for n in names}
    th = threading.Thread(target=lambda: [gaia(*cen[n]) for n in names]); th.start()
    with ThreadPoolExecutor(2) as p: print(list(p.map(chip, names)))
    th.join()
