"""CFHT MegaCam cutouts (public, CADC) around the exact predicted places; exact topocentric places at mid-exposure."""
import json, sys, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
import predict
L = {'A11': '1522055p 1525521p 2164376p 2165468p 2165469p 2170829p 2229696p 2229697p'.split(), 'A14': '2570633p 2570780p'.split()}
rows = {(q['obj'], q['productID']): q for q in json.load(open('/tmp/w/q/cadc_images.json'))}; out = {}
for o, ks in L.items():
    s = predict.build(o); f = s.fit(); u = [Time(float(rows[o, k]['time_bounds_lower']) + float(rows[o, k]['time_exposure']) / 172800, format='mjd').isot for k in ks]; ra, de, V, jd = predict.at(s, f, u, ['T14'] * len(u))
    for k, a, r, d, v in zip(ks, u, ra, de, V): w = np.sqrt(np.linalg.eigvalsh(v)); out[k] = dict(obj=o, mid=a, ra=float(r), dec=float(d), err=[round(float(w[1]), 3), round(float(w[0]), 3)], exp=rows[o, k]['time_exposure'], band=rows[o, k]['energy_bandpassName'])
json.dump(out, open('/tmp/w/cfht/places.json', 'w'), indent=1)
def dl(k):
    p = out[k]; u = f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{k}.fits.fz&CIRCLE={p['ra']:.5f}%20{p['dec']:.5f}%200.05"
    for _ in range(3):
        try: b = urllib.request.urlopen(u, timeout=90).read(); open(f'/tmp/w/cfht/{k}.fits', 'wb').write(b); return k, len(b)
        except Exception as e: err = repr(e)[:150]
    return k, err
with ThreadPoolExecutor(5) as ex: [print(x) for x in ex.map(dl, out)]
from astropy.io import fits
for k in out:
    try:
        h = fits.open(f'/tmp/w/cfht/{k}.fits'); print(k, out[k]['err'], [(x.name, x.shape) for x in h if x.data is not None], {a: h[0].header.get(a) for a in ('DATE-OBS', 'UTC-OBS', 'EXPTIME', 'EXPMEAS', 'SHUTOPEN', 'SHUTCLOS', 'MJD-OBS', 'FILTER', 'RUNID')}, h[1].header.get('GAIN'), h[1].header.get('CTYPE1'))
    except Exception as e: print(k, repr(e))
