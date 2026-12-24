"""Compare the plane of a linked pair with the 3,117 recently reported orbits (worker D's supp.json). python tools/p/plane.py F1 M1 X1 Y1 F2 M2 X2 Y2"""
import sys, json, numpy as np, lite, third
from lite import link
from search import orbit
a = sys.argv; t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = third.cloud(t, 300); k = int(round(D.t0 - link.PT[0])); X = []; V = []
for p in P: u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X.append(D.o0 + u / p[4] - link.PP[k, 0]); V.append((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2)
E = orbit.elements(np.array(X), np.array(V)); print({k: (round(float(v[0]), 3), np.percentile(v[1:], [2.5, 97.5]).round(3).tolist()) for k, v in E.items()})
pole = lambda i, n: np.array([np.sin(np.radians(i)) * np.sin(np.radians(n)), -np.sin(np.radians(i)) * np.cos(np.radians(n)), np.cos(np.radians(i))]); S = json.load(open(lite.C / 'supp.json')); me = pole(E['i'][0], E['node'][0])
R = sorted([(np.degrees(np.arccos(min(1, me @ pole(s['i'], s['node'])))), s) for s in S if s.get('node') is not None], key=lambda r: r[0])[:6]
for d, s in R: print(f"plane {d:.2f} deg", s['name'], {k: s[k] for k in ('a', 'e', 'i', 'node', 'peri', 'H', 'src')})
