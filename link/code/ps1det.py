"""Pan-STARRS DR2 detection table (their own pipeline, single exposures): is there a detection at the predicted place at the time of each exposure? Control: the same places moved by 15 arcsec, 8 directions."""
import json, sys, io, requests, numpy as np, csv
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
import predict
def main(o):
    s = predict.build(o, new=False); f = s.fit(); d = [Time(m, format='mjd').isot for m in np.arange(Time('2010-02-01').mjd, Time('2015-03-01').mjd, 1.) + .4]; ra, de, V, jd = predict.at(s, f, d, ['F51'] * len(d)); night = Time(d).mjd
    if o == 'A14' or 1:   # only nights with an exposure in the CATCH or archive list
        L = json.load(open('/tmp/w/q/A14_ps1dr2.json')) if o == 'A14' else []; M = sorted({int(q['mjd_mid']) for q in L}); k = [i for i, m in enumerate(night) if int(m) in M] if L else [i for i in range(len(night)) if d[i][5:7] in ('08', '09', '10', '11', '12', '01')][::1]
    def q(i):
        out = []; r = 60 if o == 'A11' else 40
        try: t = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv', params=dict(ra=ra[i], dec=de[i], radius=r / 3600, pagesize=5000, columns='[objID,detectID,filterID,obsTime,ra,dec,raErr,decErr,psfFlux,psfFluxErr,zp,infoFlag,psfQfPerfect]'), timeout=50)
        except Exception as e: return [('error', d[i][:10], repr(e)[:60])]
        if t.status_code != 200: return [('error', d[i][:10], t.status_code)]
        for x in csv.DictReader(io.StringIO(t.text)):
            if abs(float(x['obsTime']) - night[i]) < .5: out.append(x)
        return [(i, out)]
    with ThreadPoolExecutor(8) as ex: R = [a for r in ex.map(q, k) for a in r]
    D = [x for r in R if r[0] != 'error' for x in r[1]]; print(o, len(k), 'nights asked', sum(r[0] == 'error' for r in R), 'errors', len(D), 'detections of the right night')
    if not D: return
    U = Time([float(x['obsTime']) for x in D], format='mjd').isot; ra, de, V, jd = predict.at(s, f, list(U), ['F51'] * len(U)); c = np.cos(np.radians(de)); E = (np.array([float(x['ra']) for x in D]) - ra) * c * 3600; N = (np.array([float(x['dec']) for x in D]) - de) * 3600; hit = []; ctl = 0
    for x, u, e, n in zip(D, U, E, N):
        if np.hypot(e, n) < 1.5: hit.append(dict(utc=u, filter='?grizy'[int(x['filterID'])], ra=float(x['ra']), dec=float(x['dec']), E=round(float(e), 2), N=round(float(n), 2), sn=round(float(x['psfFlux']) / float(x['psfFluxErr']), 1), mag=round(-2.5 * np.log10(float(x['psfFlux'])) + 8.9, 2) if float(x['psfFlux']) > 0 else None, err=[x['raErr'], x['decErr']], flag=x['infoFlag'], q=x['psfQfPerfect'], objID=x['objID'])); print(o, hit[-1])
    r = np.hypot(E, N); print('detections 5 to 40 arcsec away', int(((r > 5) & (r < 40)).sum()), 'expected inside 1.5 arcsec for all nights together', round(((r > 5) & (r < 40)).sum() * 1.5**2 / (1600 - 25), 3)); json.dump(hit, open(f'/home/user/tess-moving-objects/link/work/{o}_ps1_detections.json', 'w'), indent=1)
if __name__ == '__main__': main(sys.argv[1])
