"""Archive images whose centre lies near the place of the orbit at the time of the image. CADC TAP (CFHT, Subaru, Gemini, DAO, ...) and MAST PS1. cadc_path.py NAME PRIOR"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A[:2] + ['-']
import csv, io, numpy as np, requests, legacy, json
q = """SELECT o.observationID, o.collection, o.instrument_name, o.proposal_id, o.target_name, p.time_bounds_lower, p.time_bounds_upper, p.time_exposure, p.energy_bandpassName, COORD1(CENTROID(p.position_bounds)) AS ra, COORD2(CENTROID(p.position_bounds)) AS de, AREA(p.position_bounds) AS area
FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID = p.obsID WHERE p.dataProductType = 'image' AND p.calibrationLevel >= 1 AND p.time_bounds_lower > 52600 AND o.collection IN ('CFHT','SUBARU','CFHTMEGAPIPE','NOAO','DAO','GEMINI','INT','ING','UKIRT') AND INTERSECTS(RANGE_S2D(%s, %s, %s, %s), p.position_bounds) = 1"""
rows = []
for a in range(84, 138, 6):
    y = np.arange(2003, 2027, .1); r, d, _, _ = legacy.place(2451545 + 365.25 * (y - 2000)); m = (r > a - 1) & (r < a + 7)
    if not m.any(): continue
    s = q % (a, a + 6, round(d[m].min() - .5, 2), round(d[m].max() + .5, 2))
    try: t = requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', params=dict(LANG='ADQL', FORMAT='csv', QUERY=s, MAXREC=200000), timeout=100); L = list(csv.DictReader(io.StringIO(t.text))); rows += L; print(a, t.status_code, len(L), '' if L else t.text[:200], flush=True)
    except Exception as e: print(a, repr(e)[:150], flush=True)
hit = []
if rows:
    t = np.array([(float(x['time_bounds_lower']) + float(x['time_bounds_upper'])) / 2 for x in rows]); r, d, _, _ = legacy.place(t + 2400000.5); R = np.array([float(x['ra']) for x in rows]); D = np.array([float(x['de']) for x in rows]); ar = np.array([float(x['area'] or 0) for x in rows]); s = np.hypot((R - r) * np.cos(np.radians(D)), D - d); k = np.where(s < np.sqrt(ar / 2) + .05)[0]
    for i in k[np.argsort(t[k])]: hit.append({**rows[i], 'sep_deg': round(float(s[i]), 3), 'mid': float(t[i]), 'pra': float(r[i]), 'pde': float(d[i])})
print(len(rows), 'images near the path at any time;', len(hit), 'at the right time'); [print('  ', h['collection'], h['instrument_name'], h['observationID'], str(np.datetime64('1858-11-17') + int(h['mid'])), h['time_exposure'], h['energy_bandpassName'], h['sep_deg']) for h in hit[:60]]; json.dump(hit, open(legacy.core.DL.parent / f'work/cadc_{A[0]}.json', 'w'))
