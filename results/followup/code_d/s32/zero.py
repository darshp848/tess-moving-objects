"""Pan-STARRS1 stars (MAST catalogue service) near a place, for the zero points: arrays of ra, dec, magnitude per band."""
import json, io, csv, numpy as np, requests, time
from zs import D0
def catalog(n, ra, de):
    fn = D0 / f'ps1_{n}.json'
    if not fn.exists():
        for k in range(5):
            try:
                t = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': ra, 'dec': de, 'radius': .17, 'nDetections.gte': 6, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,zMeanPSFMag,rMeanKronMag]', 'pagesize': 5000}, timeout=(10, 90)).text; R = list(csv.DictReader(io.StringIO(t))); assert len(R) > 20; json.dump(R, open(fn, 'w')); break
            except Exception as e: print('PS1', str(e)[:80], flush=True); time.sleep(2)
    R = json.load(open(fn)); F = lambda r, k: float(r[k] or -999); out = {}
    for b in 'grz': out[b] = np.array([(F(r, 'raMean'), F(r, 'decMean'), F(r, b + 'MeanPSFMag')) for r in R if 17 < F(r, b + 'MeanPSFMag') < 20.5 and abs(F(r, 'rMeanPSFMag') - F(r, 'rMeanKronMag')) < .06])
    return out
