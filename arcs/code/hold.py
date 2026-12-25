"""CADC rows whose footprint holds the exact predicted place at the time of the exposure (asked per exposure). usage: hold.py OBJ"""
import json, glob, sys, csv, re, numpy as np, urllib.parse, pred; from collections import Counter
from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time; from lists import get, path
o = sys.argv[1]; d = [q for f in glob.glob('/tmp/w/q/cadc_*.json') for q in json.load(open(f)) if 'error' not in q and q['obj'] == o]
ok = lambda q: (q['collection'] == 'CFHT' and q['instrument_name'] in ('MegaPrime', 'CFH12K') and q['productID'][-1] in 'po') or (q['collection'] in ('SUBARU', 'SUBARUCADC') and q['instrument_name'] in ('SuprimeCam', 'Suprime-Cam', 'HSC', 'Hyper Suprime-Cam', 'FOCAS')) or (q['collection'] == 'GEMINI' and q['instrument_name'][:4] == 'GMOS' and re.match('[ugrizGRY]', q['energy_bandpassName'])) or (q['collection'] == 'NOAO' and re.match('(?i)mosaic|decam|90prime|newfirm', q['instrument_name']))
E = {}
for q in d:
    if ok(q): E.setdefault((q['collection'], re.sub(r'_(oo|ok|or|os)[a-z]*_?.*$', '', q['observationID'] if q['collection'] != 'CFHT' else q['productID'][:-1])), []).append(q)
P = path(o); m = Time([p['utc'] for p in P]).mjd; ra0 = np.unwrap(np.radians([float(p['ra']) for p in P])); de0 = [float(p['dec']) for p in P]; dm0 = [float(p['dmag']) for p in P]
def hold(kv):
    k, L = kv; q = sorted(L, key=lambda q: ('_ooi_' not in q['productID'], q['productID'][-1] != 'p'))[0]; t = float(q['time_bounds_lower']) + float(q['time_exposure'] or 0) / 172800; r, e = float(np.degrees(np.interp(t, m, ra0))) % 360, float(np.interp(t, m, de0))
    s = f"select p.productID from caom2.Plane p join caom2.Observation o on o.obsID=p.obsID where o.collection='{q['collection']}' and o.observationID='{q['observationID']}' and contains(point('ICRS',{r:.5f},{e:.5f}),p.position_bounds)=1"
    a = get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s)).encode()).split()
    return dict(obj=o, name=k[1], utc=Time(t, format='mjd').isot[:19], coll=k[0], inst=q['instrument_name'], band=q['energy_bandpassName'], exp=q['time_exposure'][:6], target=q['target_name'], rel=q['dataRelease'][:10], prop=q['proposal_id'], pub=q['publisherID'], products=sorted({x['productID'] for x in L}), ra=r, dec=e, dmag=float(np.interp(t, m, dm0)), holds=(len(a) > 1) if a and a[0] == 'productID' else None)
with ThreadPoolExecutor(5) as ex: R = sorted(ex.map(hold, E.items()), key=lambda q: q['utc'])
json.dump(R, open(f'/tmp/w/q/hold_{o}.json', 'w'), indent=0); print(o, len(R), 'asked', sum(q['holds'] is None for q in R), 'no answer', Counter((q['inst'], q['holds']) for q in R))
for q in R:
    if q['holds'] is not False: print(q['obj'], q['utc'], q['inst'], q['name'], q['band'][:12], q['exp'], q['target'], q['rel'], '%.2f' % q['dmag'], q['holds'])
