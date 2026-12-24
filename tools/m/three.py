"""One orbit through three or more peaks, each pair, and leave-one-out places.
  PYTHONPATH=tools/p:tools/c python three.py OUT.json F MODE X Y  F MODE X Y  F MODE X Y ...    run in a worktree of branch linker (code of session P)"""
import sys, json, numpy as np
a = sys.argv[1:]; sys.argv = ['x']
import third
from lite import link, known
ts = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in range(1, len(a), 4)]; ts.sort(key=lambda t: t['line']['start']); K = ('chi2', 'dof', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q'); out = {}
q = link.fit(ts); out['all'] = {k: float(q[k]) for k in K if k in q}; out['tracks'] = [t['id'] for t in ts]; print('all', [t['id'] for t in ts], {k: round(v, 3) for k, v in out['all'].items()})
for i in range(len(ts)):
    s = ts[:i] + ts[i + 1:]
    if len(s) < 2: continue
    p = link.fit(s); out['without ' + ts[i]['id']] = {k: float(p[k]) for k in K if k in p}; print('without', ts[i]['id'], {k: round(float(p[k]), 3) for k in ('chi2', 'prob', 'r', 'a', 'e', 'i')})
_, D, P = third.cloud(ts, 300); E = np.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, np.cos(E), np.sin(E)], [0, -np.sin(E), np.cos(E)]]); k = int(round(D.t0 - link.PT[0])); sun = link.PP[k, 0]; sv = (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2


def el(p):
    u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = R @ (D.o0 + u / p[4] - sun); v = R @ ((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - sv); GM = link.GM; h = np.cross(x, v); r = np.linalg.norm(x)
    A = 1 / (2 / r - v @ v / GM); ev = np.cross(v, h) / GM - x / r; h /= np.linalg.norm(h); return [A, np.linalg.norm(ev), np.degrees(np.arccos(h[2])), np.degrees(np.arctan2(h[0], -h[1])) % 360, r, A * (1 - np.linalg.norm(ev))]


b = el(np.array(q['par'])); C = np.array([el(p) for p in P]); s = C.std(0); N = ('a', 'e', 'i', 'node', 'r', 'q'); out['heliocentric'] = dict(epoch_jd=float(D.t0), **dict(zip(N, map(float, b)))); out['sd'] = dict(zip(N, map(float, s)))
print('epoch', D.t0, ', '.join(f'{n} {x:.3f} +- {y:.3f}' for n, x, y in zip(N, b, s))); json.dump(out, open(a[0], 'w'), indent=1)
for r in third.rows(D, P): print(f"S{r['sector']} {r['cam']}-{r['ccd']}: {r['share']:.0%} x {r['x']:.0f} ({r['xr'][0]:.0f} to {r['xr'][1]:.0f}) y {r['y']:.0f} ({r['yr'][0]:.0f} to {r['yr'][1]:.0f}) {r.get('v', float('nan')):.1f} px/day")
