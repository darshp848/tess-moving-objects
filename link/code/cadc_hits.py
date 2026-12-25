"""CADC rows: exact place at each exposure, distance to the footprint (fetched per row), so that only images that hold the place remain."""
import json, csv, numpy as np
from collections import Counter
from astropy.time import Time
import data; R = data.ROOT; d = [q for q in json.load(open('/tmp/w/q/cadc.json')) if 'error' not in q]
P = {}
for o in ('A14', 'A11'): p = list(csv.DictReader(open(R / f'link/work/{o}_path.csv'))); P[o] = (Time([q['utc'] for q in p]).mjd, np.unwrap(np.radians([float(q['ra']) for q in p])), np.array([float(q['dec']) for q in p]))
print(Counter((q['obj'], q['collection'], q['instrument_name']) for q in d).most_common(45)); print(d[0].keys())
if __name__ != "__main__": raise SystemExit
skip = {'TESS', 'APASS', 'JCMT', 'VLASS', 'DRAO', 'NEOSSAT'}; J = []
for q in d:
    if q['collection'] in skip or 'pectrograph' in q['instrument_name'] or q['instrument_name'] in ('bench',): continue
    m, ra, de = P[q['obj']]; t = float(q['time_bounds_lower']); q['ra'] = float(np.degrees(np.interp(t, m, ra))); q['dec'] = float(np.interp(t, m, de)); q['utc'] = Time(t, format='mjd').isot[:19]; J.append(q)
json.dump(J, open('/tmp/w/q/cadc_images.json', 'w')); print(len(J))
from lists import get; import urllib.parse; from concurrent.futures import ThreadPoolExecutor
def hold(q):
    s = f"select count(*) as n from caom2.Plane p where p.productID='{q['productID']}' and p.time_bounds_lower between {float(q['time_bounds_lower'])-1e-6} and {float(q['time_bounds_lower'])+1e-6} and contains(point('ICRS',{q['ra']:.5f},{q['dec']:.5f}),p.position_bounds)=1"
    t = get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s)).encode()); L = t.split(); q['holds'] = int(L[1]) if len(L) == 2 and L[1].isdigit() else None; q['ans'] = t[:80] if q['holds'] is None else ''; return q
K = [q for q in J if q['collection'] != 'SDSS' and not (q['collection'] == 'CFHT' and q['productID'][-1] not in 'p')]; print(len(K), 'to ask')
with ThreadPoolExecutor(8) as ex: K = list(ex.map(hold, K))
json.dump(K, open('/tmp/w/q/cadc_hold.json', 'w'), indent=0); print('no answer', sum(q['holds'] is None for q in K), [q['ans'] for q in K if q['holds'] is None][:2])
for q in sorted(K, key=lambda q: (q['obj'], q['utc'])):
    if q['holds']: print(q['obj'], q['utc'], q['collection'], q['instrument_name'], q['productID'], q['energy_bandpassName'], q['time_exposure'], q['target_name'], 'rel', q['dataRelease'][:10])
