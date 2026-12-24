"""Joint orbit WITHOUT the wall that keeps orbits bound (tools/c/link.py of branch linker has one). Prints 1/a with its formal error, from the Sun and from the center of mass.
  PYTHONPATH=tools/p:tools/c python free.py OUT.json F MODE X Y F MODE X Y ...    run in a worktree of branch linker"""
import sys, json, numpy as np
a = sys.argv[1:]; sys.argv = ['x']
import third
from lite import link
ts = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in range(1, len(a), 4)]; ts.sort(key=lambda t: t['line']['start'])
q = link.fit(ts); _, D, P = third.cloud(ts, 50); GM = link.GM; k = int(round(D.t0 - link.PT[0])); V = lambda j: (link.PP[k + 1, j] - link.PP[k - 1, j]) / 2
wall = D.res; D.res = lambda p: D.white(D.pred(p) - D.Y)                         # data only: no wall, no prior on the radial speed
p = np.array(q['par'], float)
for _ in range(4): p = np.array(link.lm(D, p, 60)[0] if isinstance(link.lm(D, p, 60), tuple) else link.lm(D, p, 60), float)
r = D.res(p); J = np.stack([(D.res(p + np.eye(6)[i] * link.STEP[i]) - D.res(p - np.eye(6)[i] * link.STEP[i])) / (2 * link.STEP[i]) for i in range(6)], 1); C = np.linalg.pinv(J.T @ J)
E = np.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, np.cos(E), np.sin(E)], [0, -np.sin(E), np.cos(E)]]); M = GM * (1 + sum(np.atleast_1d(link.MASS)[1:]) if np.atleast_1d(link.MASS)[0] == 1 else 1.0)


def el(p, bary):
    u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = D.o0 + u / p[4]; v = (p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4]
    if not bary: x, v = x - link.PP[k, 0], v - V(0)
    m = 2.9591220828e-4 * (1.0013418 if bary else 1.0); x, v = R @ x, R @ v; d = np.linalg.norm(x); h = np.cross(x, v); ev = np.cross(v, h) / m - x / d; e = np.linalg.norm(ev); n = h / np.linalg.norm(h)
    return np.array([2 / d - v @ v / m, e, (h @ h) / m / (1 + e), np.degrees(np.arccos(n[2])), np.degrees(np.arctan2(n[0], -n[1])) % 360, d, x @ v / d * 1731.457])


out = dict(epoch_jd=float(D.t0), tracks=[t['id'] for t in ts], chi2=float(r @ r), dof=int(D.ndata - 6), chi2_with_wall=float(q['chi2'])); rng = np.random.default_rng(1); S = rng.multivariate_normal(p, C, 4000)
for n, b in (('heliocentric', False), ('barycentric', True)):
    m, s = el(p, b), np.array([el(z, b) for z in S]); N = ('1/a', 'e', 'q', 'i', 'node', 'r', 'radial_km_s'); out[n] = {j: [float(m[i]), float(s[:, i].std())] for i, j in enumerate(N)}; out[n]['share_unbound'] = float((s[:, 0] < 0).mean())
    print(n, ', '.join(f'{j} {m[i]:.5f} +- {s[:, i].std():.5f}' for i, j in enumerate(N)), f"unbound {out[n]['share_unbound']:.0%}; a 95%: {1 / np.percentile(s[:, 0], 97.5):.0f} au or more")
print('chi2', round(out['chi2'], 2), 'for', out['dof'], '; with the wall', round(out['chi2_with_wall'], 2)); json.dump(out, open(a[0], 'w'), indent=1)
