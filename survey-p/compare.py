"""python survey-p/compare.py A.json B.json : same field run twice. Every peak of A with z >= 6.5, is it in B within 1 px and 0.1 px/day?"""
import json, sys, numpy as np
a, b = [json.load(open(f)) for f in sys.argv[1:3]]
print('counts A', a['count']); print('counts B', b['count']); print('depth', a['depth'].get('sn'), b['depth'].get('sn'))
for n in ('fwd', 'rev'):
    Q = np.array([[h['x'], h['y'], h['vx'] * 10, h['vy'] * 10, h['z']] for h in b['peaks'][n]]); d = []; miss = []
    for h in a['peaks'][n]:
        p = np.array([h['x'], h['y'], h['vx'] * 10, h['vy'] * 10]); k = np.where(np.abs(Q[:, :4] - p).max(1) < 1)[0]
        if len(k): d.append(np.abs(Q[k, 4] - h['z']).min())
        else: miss.append((round(h['x']), round(h['y']), round(h['z'], 2), h['good']))
    print(n, len(a['peaks'][n]), len(Q), 'matched', len(d), 'largest z difference', round(max(d), 3) if d else None, 'not matched', miss)
