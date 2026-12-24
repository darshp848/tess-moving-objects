"""Own check of signal 3's measured ground positions against every TNO and Centaur in JPL's list (two-body, geocentre),
by place on four dates and by orbit. Reuses the tested functions of sky_check2.py. One JPL query, a few seconds of work."""
import math, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np
S = r'C:\Users\darsh\AppData\Local\Temp\claude\s\946108942251\scratchpad'
src = open(S + r'\sky_check2.py', encoding='utf-8').read()
exec(src[:src.index('F = {(23, 1, 2)')])                                    # get, header, sky, sexa, jpl
a = src.index('import math, time'); exec(src[a:src.index('def narrow(q)')])  # elements, places
D = elements(); print(len(D), 'JPL objects;', round(time.time() - T0), 's')
P = [('2017-03-16', 2457828.7934, 194.730710, 24.709382), ('2018-02-14', 2458163.8369, 196.553749, 23.804177), ('2021-06-01', 2459366.5455, 198.800931, 22.697414), ('2024-04-01', 2460401.6785, 203.93345, 20.77095)]
sep = []
for n, jd, ra0, de0 in P:
    ra, de, r, d, ok = places(D, jd); x, y = np.radians(de), math.radians(de0)
    s = np.degrees(np.arccos(np.clip(np.sin(x) * math.sin(y) + np.cos(x) * math.cos(y) * np.cos(np.radians(ra - ra0)), -1, 1))); s[~ok] = 999; sep.append(s); k = np.argsort(s)[:3]
    print(n, [(D[i][0].strip(), round(float(s[i]), 2), 'deg', round(float(r[i]), 1), 'au', 'U', D[i][9]) for i in k])
m = np.max(sep, 0); k = np.argsort(m)[:5]; print('nearest on all four dates (largest of the four distances):'); [print('  ', D[i][0].strip(), round(float(m[i]), 2), 'deg, U', D[i][9]) for i in k]
E = np.array([[float(q) for q in z[2:7]] for z in D]); T = [0.1637, 45.688, 27.878, 98.645, 159.58]      # e a i om w
dang = lambda u, v: np.abs((u - v + 180) % 360 - 180)
pole = lambda i, o: np.array([np.sin(i) * np.sin(o), -np.sin(i) * np.cos(o), np.cos(i)]); w = np.degrees(np.arccos(np.clip(pole(math.radians(T[2]), math.radians(T[3])) @ pole(np.radians(E[:, 2]), np.radians(E[:, 3])), -1, 1)))
k = np.argsort(w)[:8]; print('nearest orbit planes:'); [print('  ', D[i][0].strip(), 'plane', round(float(w[i]), 2), 'deg; a', round(E[i, 1], 2), 'e', round(E[i, 0], 3), 'peri off', round(float(dang(E[i, 4], T[4]))), 'U', D[i][9]) for i in k]
print('seconds', round(time.time() - T0))
