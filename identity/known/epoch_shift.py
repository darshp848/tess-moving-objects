"""How far the shortcut of screen.py and leads.py (state moved to the day grid along a straight line, velocity unchanged) puts our ground orbits off, against a proper step (half-kick, drift, half-kick)."""
import json, numpy as np, core
GO = json.load(open('../data/ground_orbits.json'))
def acc(x, t):
    k = t - core.TG; i = int(np.floor(k)); f = k - i; Q = core.P[i] * (1 - f) + core.P[i + 1] * f; d = Q - x; return (core.GM * core.MASS[:, None] * d / (np.linalg.norm(d, axis=1)**3)[:, None]).sum(0)
t = np.array([2451545., 2457000.5, 2461030.985495, 2461028.973]); ob = core.earth(t)
for g, o in GO.items():
    X = np.array(o['state']); t0 = o['epoch']; t1 = float(np.round(t0 - core.TG) + core.TG); h = t1 - t0; A = np.r_[X[:3] + h * X[3:], X[3:]]
    v = X[3:] + h / 2 * acc(X[:3], t0); x = X[:3] + h * v; v = v + h / 2 * acc(x, t1); B = np.r_[x, v]; u = [core.look(Y, t1, t, ob, core.P, core.MASS) for Y in (A, B)]; u = [a / np.linalg.norm(a, axis=1)[:, None] for a in u]
    print(g, 'epoch off the grid by %+.3f d' % h, 'shortcut error in arcsec at 2000, 2014, Dec 2025:', (np.linalg.norm(u[0] - u[1], axis=1) * core.AS)[:3].round(1))
    if g == 'A6': c = core.unit(152.4365, 19.346); o1 = core.ground(2461028.973068, 'V00'); tt = core.utc2tdb([2461028.973068]); print('   A6 to C1M76NP (V00):', [round(float(np.linalg.norm(d / np.linalg.norm(d) - c) * core.AS), 2) for d in (core.look(Y, t1, tt, o1, core.P, core.MASS)[0] for Y in (A, B))])
