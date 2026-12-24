"""Compare two result files of the same field: compare.py MINE.json THEIRS.json . Prints counts, depth and matched peaks."""
import json, sys
a, b = (json.load(open(f)) for f in sys.argv[1:3])
print(a['sector'], a['cam'], a['ccd'], a['mode'], 'frames', a['frames'], b['frames'], 'bins', a['bins'], b['bins'])
for d in ('fwd', 'rev'): print(d, 'counts mine  ', a['count'][d]); print(d, 'counts theirs', b['count'][d], 'SAME' if a['count'][d] == b['count'][d] else 'DIFFERENT')
print('depth', a['depth'].get('sn'), b['depth'].get('sn'))
for d in ('fwd', 'rev'):
    P, Q = ([h for h in r['peaks'][d] if h['good']] for r in (a, b)); m = 0; w = [0, 0]; lone = []
    for h in P:
        q = min(Q, key=lambda q: abs(q['x'] - h['x']) + abs(q['y'] - h['y']), default=None)
        if q and abs(q['x'] - h['x']) + abs(q['y'] - h['y']) < 3: m += 1; w = [max(w[0], abs(q['x'] - h['x']) + abs(q['y'] - h['y'])), max(w[1], abs(q['z'] - h['z']))]
        else: lone.append((round(h['x']), round(h['y']), round(h['z'], 2)))
    print(d, 'peaks 6.5+', len(P), len(Q), 'matched', m, 'largest shift px', round(w[0], 3), 'largest dz', round(w[1], 3), 'only mine', lone)
for h in a['peaks']['fwd'] + a['peaks']['rev']:
    if h['good'] and h['z'] >= 7.5: print(f"  z {h['z']:.2f} x {h['x']:.1f} y {h['y']:.1f}", [o['name'] for o in h.get('known', [])])
