"""Jobs of round 1: exact places from ground orbits. V: scale of the planted objects (V - T = 0.65), from S/N in the first sector and the measured S/N of V 20.5 there."""
import csv, json, numpy as np
P = {(r['obj'], int(r['sector']), int(r['cam']), int(r['ccd'])): r for r in csv.DictReader(open('refloor/places.csv'))}
Z1 = dict(A3=(9.8, 19.68, (19, 1, 4)), A4=(8.2, 32.62, (7, 1, 3)), A5=(8.4, 26.6, (7, 1, 4)), A11=(9.6, 21.33, (18, 1, 3)), A2=(8.6, 27., (17, 1, 3)))
JOBS = [('s0059_1_4_r1536', (59, 1, 4), (1536, 1792), ['A3']), ('s0061_1_4_r1792', (61, 1, 4), (1792, 2048), ['A4', 'A5']), ('s0058_1_4_r1536', (58, 1, 4), (1536, 1792), ['A11']), ('s0085_1_4_r1536', (85, 1, 4), (1536, 1792), ['A11']),
        ('s0088_1_3_r1792', (88, 1, 3), (1792, 2048), ['A4']), ('s0088_1_4_r1792', (88, 1, 4), (1792, 2048), ['A5']), ('s0057_1_4_r0', (57, 1, 4), (0, 256), ['A2'])]
O = {}
for n, f, rows, who in JOBS:
    B = []
    for o in who:
        r = P[(o, *f)]; z, sn, f1 = Z1[o]; d1 = float(P[(o, *f1)]['delta']); d2 = float(r['delta']); V = 20.5 + 2.5 * np.log10(sn / z) + 5 * np.log10(d2 / d1); v = [float(r['vx']), float(r['vy'])]; x, y = float(r['x']), float(r['y'])
        B.append(dict(who=o, x=[x, x], y=[y, y], margin=5, speed=[round(np.hypot(*v) - .0, 2)] * 2, v=v, delta=d2, V=round(V, 2), source='ground orbit'))
    O[n] = dict(field=f, rows=rows, boxes=B)
json.dump(O, open('refloor/jobs.json', 'w'), indent=1)
for n in O:
    for b in O[n]['boxes']: print(f"| {n} | {b['who']} | {b['x'][0]}, {b['y'][0]} | {b['v'][0]}, {b['v'][1]} | {b['V']} |")
