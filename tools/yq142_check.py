"""Signal 4's orbit run back to December 2000 against the lost object 2000 YQ142, and signal 4 against all JPL distant objects.
Two-body motion about the Sun; the size of that error is shown with known objects moved over the same 19 years."""
import math, sys, time, urllib.parse, urllib.request, json
import numpy as np
S = r'C:\Users\darsh\AppData\Local\Temp\claude\s\946108942251\scratchpad'; src = open(S + r'\sky_check2.py', encoding='utf-8').read()
exec(src[:src.index('F = {(23, 1, 2)')]); a = src.index('import math, time'); exec(src[a:src.index('def narrow(q)')])
D = elements(); O = json.load(open(S + r'\peak4_orbit.json')) if len(sys.argv) > 1 else None
a, e, i, om, w, q, r0, ep = 39.19, .103, 16.802, 335.62, 122.95, 35.14, 35.34, 2458828.434
if O:
    el = O.get('elements') or O.get('orbit', {}).get('elements') or {}; print('orbit file keys', list(O)[:14]); a, e, i, om, w = [el.get(k, v) for k, v in zip(('a', 'e', 'i', 'node', 'peri'), (a, e, i, om, w))]
sep = lambda r1, d1, r2, d2: math.degrees(math.acos(min(1, math.sin(math.radians(d1)) * math.sin(math.radians(d2)) + math.cos(math.radians(d1)) * math.cos(math.radians(d2)) * math.cos(math.radians(r1 - r2)))))
best = None                                                                    # mean anomaly from the measured place: RA 76.5601, Dec +39.7577 on 2019-12-11.0
for s in (1, -1):
    E = math.acos(max(-1, min(1, (1 - r0 / a) / e))) * s; M = math.degrees(E - e * math.sin(E)); z = ['signal 4', ep, e, a, i, om, w, M, 7.1, '-']; ra, de, *_ = places([z], 2458828.5); d = sep(ra[0], de[0], 76.5601, 39.7577); best = min(best or (9e9,), (d, M))
M = best[1]
for step in (1, .1, .01, .001): M = min((M + k * step for k in range(-15, 16)), key=lambda m: sep(*[float(v[0]) for v in places([['x', ep, e, a, i, om, w, m, 7, '-']], 2458828.5)[:2]], 76.5601, 39.7577))
z = ['signal 4', ep, e, a, i, om, w, M, 7.1, '-']; ra, de, r, d, _ = places([z], 2458828.5); print(f'signal 4 in Dec 2019: RA {ra[0]:.4f} Dec {de[0]:+.4f} r {r[0]:.2f}  off the measured place by {sep(ra[0], de[0], 76.5601, 39.7577) * 3600:.0f}"')
Y = [x for x in D if '2000 YQ142' in x[0]][0]
for jd, n in ((2451900.5, '2000-12-22'), (2451902.5, '2000-12-24')):
    A, B = places([z], jd), places([Y], jd); print(f'{n}: signal 4 RA {A[0][0]:.3f} Dec {A[1][0]:+.3f} r {A[2][0]:.1f} | 2000 YQ142 RA {B[0][0]:.3f} Dec {B[1][0]:+.3f} | apart {sep(A[0][0], A[1][0], B[0][0], B[1][0]):.2f} deg')
for jd, ra0, de0, n in ((2458828.5, 76.5601, 39.7577, '2019-12-11'), (2461399.5, 92.9495, 38.9339, '2026-12-25')):
    P = places(D, jd); s = np.array([sep(x, y, ra0, de0) for x, y in zip(P[0], P[1])]); k = np.argsort(s)[:4]; print(n, [(D[j][0].strip(), round(float(s[j]), 2), 'deg', round(float(P[2][j]), 1), 'au', 'U', D[j][9]) for j in k])
A = places([z], 2461399.5); print(f'signal 4 on 2026-12-25 by two-body: off the cloud run\'s place by {sep(A[0][0], A[1][0], 92.9495, 38.9339):.3f} deg (size of the two-body error over 7 years)')
