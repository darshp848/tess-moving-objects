"""Exposures of the NOIRLab Source Catalog DR2 (to November 2019) and of the MC catalogue of DELVE DR3 near the clouds within 75 days: fields that the Legacy table lacks."""
import cloud, decam, csv, io, numpy as np
from concurrent.futures import ThreadPoolExecutor
import time
def q(s):
  for k in range(8):
    t = decam.get('https://datalab.noirlab.edu/tap/sync', tries=3, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s)).decode()
    if t.lstrip()[:8] == 'exposure' or t.lstrip()[:6] == 'measid': return list(csv.DictReader(io.StringIO(t.strip())))
    time.sleep(6 + 4 * k)
  raise RuntimeError(t[:200])
def one(no):
    o = cloud.tracks()[no]; t0 = o['track']['btjd'][4] + 56999.5; C = cloud.Cloud(no, n=300, span=80); g = [C.places(t0 + d) for d in (-75, -50, -25, 0, 25, 50, 75)]; ra = [np.median(np.unwrap(a[0], period=360)) for a in g]; de = [np.median(a[1]) for a in g]; out = []
    for tab, col in (('nsc_dr2.exposure', 'exposure,instrument,mjd,ra,dec,filter,exptime,depth95'),):
        w = f"mjd between {t0-75} and {t0+75} and ra between {min(ra)%360-1.6} and {max(ra)%360+1.6} and dec between {min(de)-1.4} and {max(de)+1.4}"
        for r in q(f"select {col} from {tab} where {w}"):
            m = float(r['mjd']); x = np.interp(m, t0 + np.array([-75, -50, -25, 0, 25, 50, 75]), ra); y = np.interp(m, t0 + np.array([-75, -50, -25, 0, 25, 50, 75]), de); d = np.hypot((float(r['ra']) - x) * np.cos(np.radians(y)), float(r['dec']) - y)
            if d < (1.15 if r['instrument'] == 'c4d' else .6): out.append((round(m - t0, 1), r['instrument'], r['filter'], r['exposure'], float(r['exptime']), r['depth95'][:5], round(d, 2)))
    return no, sorted(out)
import json, os, sys
L = [n for n, o in cloud.tracks().items() if o['sector'] <= 19]
ALL = {}
with ThreadPoolExecutor(2) as p:
    for f in [p.submit(one, n) for n in L]:
        try: n, r = f.result(); ALL[n] = r; json.dump(ALL, open(os.environ['OPEN_WORK'] + '/nscexp.json', 'w'), default=float); print(n, cloud.tracks()[n]['name'], len(r), r[:9], flush=True)
        except Exception as e: print('failed', repr(e)[:150], flush=True)
