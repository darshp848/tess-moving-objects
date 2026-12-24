"""CADC (CFHT, Subaru, Gemini): images whose field centre is within 0.75 deg of the peak 2 place at their own time, 2004-2026.
One query per half year: circle of 6 deg round the half-year's mean place, time inside the half year; exact test done here.
Names, times and filters only; no pixels. Orbit: orbit_theirs.json."""
import json, time, io, csv, numpy as np, requests, eph
from concurrent.futures import ThreadPoolExecutor
J = json.load(open('orbit_theirs.json')); O = eph.Orbit(J['barycentric_icrf_state_au_auday'], J['epoch_jd_tdb'], 2452900, 2461500)
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'; W = '/home/user/work-r/peak2/'
def sky(mjd):
    tdb, ob = eph.observer(np.atleast_1d(mjd) + 2400000.5, None); return O.seen(tdb, ob)[:2]
def one(t0):
    t1 = t0 + 182.7; g = np.arange(t0, t1, 5.); ra, de = sky(g); u = np.c_[np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))].mean(0); u /= np.linalg.norm(u); r0 = np.degrees(np.arctan2(u[1], u[0])) % 360; d0 = np.degrees(np.arcsin(u[2]))
    q = ("SELECT o.collection, o.instrument_name, o.observationID, p.productID, p.time_bounds_lower, p.time_exposure, p.energy_bandpassName, COORD1(CENTROID(p.position_bounds)), COORD2(CENTROID(p.position_bounds)) "
         "FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE o.collection IN ('CFHT','SUBARU','GEMINI') AND p.time_bounds_lower BETWEEN %.2f AND %.2f AND INTERSECTS(CIRCLE('ICRS',%.4f,%.4f,6.0), p.position_bounds)=1" % (t0, t1, r0, d0))
    for k in range(3):
        try:
            r = S.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', params=dict(LANG='ADQL', FORMAT='csv', QUERY=q), timeout=(15, 240))
            if r.status_code == 200 and r.text.startswith('collection'): return t0, list(csv.reader(io.StringIO(r.text)))[1:]
        except requests.RequestException: pass
        time.sleep(5)
    return t0, None
T = np.arange(53005., 61400., 182.7); hits = []; bad = []; n = 0
with ThreadPoolExecutor(3) as ex:
    for t0, rows in ex.map(one, T):
        if rows is None: bad.append(float(t0)); continue
        n += len(rows)
        for r in rows:
            try: t = float(r[4]); ra, de = sky(t); sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de[0])) * np.sin(np.radians(float(r[8]))) + np.cos(np.radians(de[0])) * np.cos(np.radians(float(r[8]))) * np.cos(np.radians(ra[0] - float(r[7]))), -1, 1)))
            except ValueError: continue
            if sep < 0.75: hits.append(dict(collection=r[0], instrument=r[1], obs=r[2], product=r[3], mjd=t, exptime=r[5], band=r[6], centre_ra=float(r[7]), centre_dec=float(r[8]), sep_deg=float(sep), obj_ra=float(ra[0]), obj_dec=float(de[0])))
        print(time.strftime('%H:%M:%S'), 'half year from MJD', int(t0), 'rows', len(rows), 'hits so far', len(hits), flush=True); json.dump(dict(rows_read=n, no_answer=bad, hits=hits), open('cadc_search.json', 'w'), indent=1)
print('done: rows', n, 'no answer', bad, 'hits', len(hits))
for h in hits: print(h)
