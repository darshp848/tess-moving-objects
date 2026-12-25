"""Bok NEO survey (CATCH service): images that hold the place, printed as they arrive. usage: bok.py OBJ SOURCE START STOP STEP_DAYS"""
import sys, csv, json, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from astropy.time import Time
from lists import P, get
o, src, a, b, st = sys.argv[1:6]; st = int(st); q = [r for r in P[o] if a <= r['utc'] <= b][::st]; m = Time([r['utc'] for r in P[o]]).mjd; RA = np.unwrap(np.radians([float(r['ra']) for r in P[o]])); DE = [float(r['dec']) for r in P[o]]
def one(r):
    t = Time(r['utc']); return r['utc'], get(f"https://catch-api.astro.umd.edu/fixed?ra={r['ra']}&dec={r['dec']}&sources={src}&radius=30&intersection_type=ImageIntersectsArea&start_date={(t-st/2).iso[:10]}&stop_date={(t+st/2).iso[:10]}", n=2)
out = {}; bad = 0
with ThreadPoolExecutor(6) as ex:
    for f in as_completed([ex.submit(one, r) for r in q]):
        u, j = f.result()
        try: d = json.loads(j).get('data', [])
        except Exception: bad += 1; print('no answer', u, j[:80], flush=True); continue
        for v in d:
            t = (v['mjd_start'] + v['mjd_stop']) / 2; ra, de = np.degrees(np.interp(t, m, RA)), np.interp(t, m, DE); c = np.array([[float(x) for x in p.split(':')] for p in v['fov'].split(',')]) if v.get('fov') else None
            if c is not None and c[:, 0].min() < ra < c[:, 0].max() and c[:, 1].min() < de < c[:, 1].max(): out[v['product_id']] = dict(obj=o, mjd_mid=t, ra=float(ra), dec=float(de), exposure=v['exposure'], filter=v['filter'], product=v['product_id'], archive=v['archive_url'], cutout=v['cutout_url'], maglimit=v.get('maglimit'), seeing=v.get('seeing')); print(o, Time(t, format='mjd').isot[:19], round(float(ra), 4), round(float(de), 4), v['product_id'].split(':')[-1], v['filter'], v.get('maglimit'), v.get('seeing'), flush=True)
        json.dump(list(out.values()), open(f'/tmp/w/q/{o}_{src}.json', 'w'), indent=0)
print('done', o, src, len(q), 'queries', bad, 'without answer', len(out), 'images')
