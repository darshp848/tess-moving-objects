import json, numpy as np
O = json.load(open('refloor/jobs.json'))
for n, x, y, v, d in (('s0020_1_1', 1120.4, 1823.6, [3.46, -.04], 36.64), ('s0047_1_1', 1705.0, 1823.1, [3.6, -.1], 35.87)):
    V = 20.5 + 2.5 * np.log10(33.8 / 7.3) + 5 * np.log10(d / 36.64); s = float(np.hypot(*v)); O[n]['boxes'].append(dict(who='A13', x=[x, x], y=[y, y], margin=5, speed=[s, s], v=v, delta=d, V=round(float(V), 2), source='ground orbit'))
    print(f"| S{int(n[1:5])} {n[6]}-{n[8]} | A13, ground orbit | s0020_1_1 (1120.4, 1823.7) z 7.3 | exact | {x} | {y} | {s:.1f} | {V:.2f} |")
json.dump(O, open('refloor/jobs.json', 'w'), indent=1)
