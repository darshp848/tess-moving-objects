"""Calar Alto archive (public SIAP service): images whose center is within 0.4 deg of the predicted place at that date."""
import csv, io, time, urllib.request, numpy as np; from astropy.io.votable import parse_single_table; from astropy.time import Time
P = list(csv.DictReader(open('/home/user/tess-moving-objects/arcs/work/A13_path.csv'))); T = Time([p['utc'] for p in P]).mjd; ra = [float(p['ra']) for p in P]; de = [float(p['dec']) for p in P]; seen = {}; first = True; near = []
for y in range(2000, 2027):
    k = [i for i, p in enumerate(P) if p['utc'][:4] == str(y)]; a, b = np.mean([ra[i] for i in k]), np.mean([de[i] for i in k])
    try: t = parse_single_table(io.BytesIO(urllib.request.urlopen(f'http://caha.sdc.cab.inta-csic.es/calto/jsp/siap.jsp?POS={a:.3f},{b:.3f}&SIZE=5', timeout=60).read())).to_table()
    except Exception as e: print(y, 'ERROR', repr(e)[:120]); continue
    if first: print(t.colnames); first = False
    n = 0
    for r in t:
        s = ' '.join(str(v) for v in r)
        if s in seen: continue
        seen[s] = 1; n += 1; c = {x.lower(): r[x] for x in t.colnames}
        try:
            d = next(v for q, v in c.items() if 'date' in q or 'mjd' in q); d = Time(float(d), format='mjd' if float(d) < 1e6 else 'jd').mjd if str(d).replace('.', '').isdigit() else Time(str(d).strip().replace(' ', 'T')).mjd
            r0 = float(next(v for q, v in c.items() if q.startswith('ra') or 'ra_' in q)); d0 = float(next(v for q, v in c.items() if q.startswith('de')))
        except Exception as e: print('row', s[:200], repr(e)); break
        sep = np.hypot((r0-np.interp(d, T, ra))*np.cos(np.radians(d0)), d0-np.interp(d, T, de))
        if d > T[0] and sep < .4: near.append((round(float(sep), 3), s[:220]))
    print(y, len(t), 'rows,', n, 'not seen before', flush=True); time.sleep(1)
print('near', len(near)); [print(q) for q in sorted(near)[:30]]
