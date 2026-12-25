"""Large-telescope images at CADC that hold the place (footprint asked per image)."""
import json, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from lists import get
d = json.load(open('/tmp/w/q/cadc_images.json')); K = [q for q in d if (q['collection'] == 'CFHT' and q['productID'].endswith('p')) or q['collection'] in ('SUBARU', 'SUBARUCADC', 'GEMINI', 'CFHTMEGAPIPE') or q['instrument_name'] in ('mosaic3', 'decam', 'mosaic_1', 'mosaic_2')]
def hold(q):
    s = f"select p.productID from caom2.Plane p join caom2.Observation o on o.obsID=p.obsID where o.observationID='{q['observationID']}' and o.collection='{q['collection']}' and contains(point('ICRS',{q['ra']:.5f},{q['dec']:.5f}),p.position_bounds)=1"
    t = get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s)).encode()); L = t.split(); q['holds'] = q['productID'] in L if L and L[0] == 'productID' else None; return q
with ThreadPoolExecutor(8) as ex: K = list(ex.map(hold, K))
json.dump(K, open('/tmp/w/q/cadc_big.json', 'w'), indent=0); print(len(K), 'asked; no answer', sum(q['holds'] is None for q in K))
for q in sorted(K, key=lambda q: (q['obj'], q['utc'])):
    if q['holds'] or (q['holds'] is None): print(q['obj'], q['utc'], q['collection'], q['instrument_name'], q['productID'], q['energy_bandpassName'], q['time_exposure'][:6], q['target_name'], 'rel', q['dataRelease'][:10], q['holds'], round(q['ra'], 4), round(q['dec'], 4))
