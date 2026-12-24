"""List the forward peaks with z >= 7.5 that pass the cuts and have no known-object match, with what the files say about them.

  python review/reversed/unexplained.py /home/user/work-r/reversed/json     (after collect.py)

Direction: from the sky track in worker D's *_known.json where present: motion in ecliptic longitude and latitude (px/day).
Expected for a distant object near opposition: longitude rate negative (retrograde), latitude rate near zero.
"""
import json, sys, glob, re, csv, numpy as np
from pathlib import Path
from astropy.coordinates import SkyCoord
import astropy.units as u
SRC = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent
P = json.load(open(SRC.parent / 'peaks.json'))
TR = {}
for f in glob.glob(str(SRC / '*/results/part-*/*_known.json')):
    m = re.match(r'(s\d+_\d_\d)(_slow)?_known', Path(f).name); K = json.load(open(f))
    for n in ('fwd', 'rev'):
        for p in K[n]: TR[(m[1], 'slow' if m[2] else 'fast', n, round(p['x']), round(p['y']))] = p
rows = []
for p in P:
    if not (p['good'] and p['z'] >= 7.5) or (p['dir'] == 'fwd' and p['is_known']): continue
    k = TR.get((p['field'], p['mode'], p['dir'], round(p['x']), round(p['y']))); r = dict(field=p['field'], mode=p['mode'], dir=p['dir'], x=round(p['x'], 1), y=round(p['y'], 1), z=round(p['z'], 2), z_before_local=round(p['z0loc'] or p['z'], 2),
                                                                                         speed=round(float(np.hypot(p['vx'], p['vy'])), 2), delta_au=round(p['delta'], 1))
    if k:
        c = SkyCoord(k['track']['ra'] * u.deg, k['track']['dec'] * u.deg).barycentrictrueecliptic; t = np.array(k['track']['btjd']); dt = t[-1] - t[0]
        r['dlon_px_day'] = round(float((c.lon.deg[-1] - c.lon.deg[0]) * np.cos(np.deg2rad(c.lat.deg.mean())) * 3600 / 21 / dt), 2); r['dlat_px_day'] = round(float((c.lat.deg[-1] - c.lat.deg[0]) * 3600 / 21 / dt), 2)
        r['ecl_lat'] = round(float(c.lat.deg.mean()), 1); r['other'] = ';'.join(f"{o['cls']}:{o['name']}" for o in k['objects'])[:80]
    s = np.array(p['seg']); w = np.array(p['segd']); r['seg_sn'] = ' '.join(f'{v:.1f}' for v in s); r['half_sn'] = ' '.join(f'{v:.1f}' for v in p['half'])
    v = p.get('vet') or {}; r['V'] = round(v.get('V', np.nan), 1); r['shape'] = round(v.get('shape', np.nan), 2); r['odd'] = round(v.get('odd', np.nan), 1); r['even'] = round(v.get('even', np.nan), 1)
    r['edge_px'] = round(float(min(min(q[0], q[1], 2047 - q[0], 2047 - q[1]) for q in p['ends'] + [[p['x'], p['y']]])), 0)
    rows.append(r)
rows.sort(key=lambda r: (r['mode'], r['dir'], r['field']))
k = list(dict.fromkeys(q for r in rows for q in r)); w = csv.DictWriter(open(HERE / 'unexplained_7.5.csv', 'w', newline=''), k); w.writeheader(); w.writerows(rows)
for r in rows: print(' | '.join(f'{r.get(q, "")}' for q in k))
