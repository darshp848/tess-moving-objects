"""Elements of the joint orbit of a linked pair (heliocentric, ecliptic J2000) with their spread, and JPL objects with a similar plane.
cd LINKER_WORKTREE; PYTHONPATH=tools/p python REPO/tools/h/orbit_elements.py JPL.json F1 M1 X1 Y1 F2 M2 X2 Y2      JPL.json = sbdb_query answer"""
import sys, json, numpy as np, lite, third
from lite import link
from search import orbit
a = sys.argv[1:]; t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = third.cloud(t, 300); k = int(round(D.t0 - link.PT[0])); X = []; V = []
for p in P: u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X.append(D.o0 + u / p[4] - link.PP[k, 0]); V.append((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2)
E = orbit.elements(np.array(X), np.array(V)); print(a[1:], 'epoch JD', round(D.t0, 1)); print('  ', {k: (round(float(v[0]), 3), np.percentile(v[1:], [2.5, 97.5]).round(3).tolist()) for k, v in E.items()})
pole = lambda i, n: np.array([np.sin(np.radians(i)) * np.sin(np.radians(n)), -np.sin(np.radians(i)) * np.cos(np.radians(n)), np.cos(np.radians(i))]); J = json.load(open(a[0])); f = J['fields']; me = pole(E['i'][0], E['node'][0]); R = []
for r in J['data']:
    r = dict(zip(f, r))
    if r['i'] and r['om']: R.append((float(np.degrees(np.arccos(min(1, me @ pole(float(r['i']), float(r['om'])))))), r))
print('  ', len(R), 'JPL objects; nearest planes:')
for d, r in sorted(R, key=lambda r: r[0])[:8]: print(f"     {d:.2f} deg", {k: r[k] for k in ('full_name', 'a', 'e', 'i', 'q', 'om', 'w', 'H', 'condition_code', 'data_arc')})
