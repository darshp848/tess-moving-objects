"""CFHT MegaCam cutouts (calibrated 'p' files) at the predicted place from CADC. python cfht_get.py ORBIT.json HALF_ARCSEC id@mjdmid ..."""
import sys, json, os, time, requests, places, ls1
from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); half = float(sys.argv[2])
def one(a):
    i, m = a.split('@'); p = places.places(o, [(float(m) + 2400000.5, '568')])[0]; fn = f'{ls1.SP}/cfht/{i}.fits'
    if os.path.exists(fn): return i, 'have', p
    for k in range(5):
        try:
            r = requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', params=dict(ID=f'cadc:CFHT/{i}p.fits.fz', CIRCLE=f"{p['ra']:.5f} {p['dec']:.5f} {half / 3600:.5f}"), timeout=(12, 45))
            if r.ok: open(fn, 'wb').write(r.content); return i, len(r.content), p
            e = f'{r.status_code} {r.text[:100]}'
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(2)
    return i, e, p
with ThreadPoolExecutor(4) as ex:
    for i, n, p in ex.map(one, sys.argv[3:]): print(i, n, round(p['ra'], 5), round(p['dec'], 5), [round(v, 2) for v in p['axes']], flush=True)
