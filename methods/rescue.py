"""Slow peaks that the present cuts reject and the weighted segment test keeps, from saved field results; forward and reversed.
python -m methods.rescue 'results/part-*/s*_slow.json' [ZMIN]"""
import search, glob, json, sys, numpy as np
from methods.wcut import good_w
z0 = float(sys.argv[2]) if len(sys.argv) > 2 else 7.5; n = dict(fwd=0, rev=0); nf = 0
for f in sorted(glob.glob(sys.argv[1])):
    r = json.load(open(f))
    if 'peaks' not in r or 'sector' not in r: continue
    nf += 1
    for k in ('fwd', 'rev'):
        keep = [h for h in r['peaks'][k] if h['good']]
        for h in r['peaks'][k]:
            if h['good'] or h['z'] < z0 or not good_w(h): continue
            if any(np.hypot(h['x'] - q['x'], h['y'] - q['y']) < 12 for q in keep): continue        # side lobe of a peak that is already listed
            keep.append(h); n[k] += 1; print(k, f"S{r['sector']} {r['cam']}-{r['ccd']}", f"x {h['x']:.0f} y {h['y']:.0f} {np.hypot(h['vx'], h['vy']):.1f} px/day z {h['z']:.1f}", [o['name'] for o in h.get('known', [])][:1])
print(nf, 'fields, rescued', n)
