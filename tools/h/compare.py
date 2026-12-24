"""Compare the check run on S19 1-2 with the lead's result."""
import json, sys
a, b = [f'{p}/s0019_1_2' for p in sys.argv[1:3]]
for s in ('', '_slow'):
    A, B = json.load(open(a + s + '.json')), json.load(open(b + s + '.json')); print('fast' if not s else 'slow')
    for n in ('fwd', 'rev'): print(' ', n, 'mine', A['count'][n], '\n      lead', B['count'][n])
    print('  depth mine', A['depth']['sn'], 'lead', B['depth']['sn'])
    for n in ('fwd', 'rev'):
        for h, g in zip(A['peaks'][n], B['peaks'][n]):
            if h['good'] and h['z'] >= 7 or g['good'] and g['z'] >= 7: print('  ', n, *(f'{h[c]:.2f}/{g[c]:.2f}' for c in ('x', 'y', 'vx', 'vy', 'z')), [o['name'] for o in h.get('known', [])])
