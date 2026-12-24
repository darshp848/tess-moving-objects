"""Pair 2 and the third sector S67 1-4. cd LINKER_WORKTREE; PYTHONPATH=tools/p python REPO/tools/h/three_fit.py RESULT_s0067_1_4_slow.json X Y
1. Path on S67 1-4 predicted by the two-sector orbit alone (S67 not used). 2. One orbit for all three. 3. The same with the third peak moved to random places."""
import sys, json, numpy as np, lite, third, ahead, link_all as A
from lite import link, known, ephem
t = [third.track('s0013_1_2', 'slow', 73, 1988), third.track('s0027_1_1', 'slow', 120, 2026)]; q, D, P = third.cloud(t, 600)
ahead.headers([67], (1,), (4,)); h = ahead.H[67, 1, 4]; w = ahead.cen(67, 1, 4)[0]; tt = np.array([h['t0'], (h['t0'] + h['t1']) / 2, h['t1']]) + 2457000; O = []
def path(p):
    rho = 1 / p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = D.o0 + rho * u; v = rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u; o = []
    for T in tt:
        ob = ephem.tess([T])[0]; lt = 0
        for _ in range(4): d = link.propagate(x, v, D.t0, np.array([T - lt]), link.PT[0], link.PP, link.MASS)[0, :3] - ob; lt = np.linalg.norm(d) / link.C
        o.append(np.array(known.sky2pix(w, *known.unit2sky((d / np.linalg.norm(d))[:, None])))[:, 0])
    return np.array(o)
O = np.array([path(p) for p in P]); b = O[0]
print('two-sector orbit alone, S67 1-4: start', b[0].round(1), 'middle', b[1].round(1), 'end', b[2].round(1), 'mean velocity px/day', ((b[2] - b[0]) / (tt[2] - tt[0])).round(2)); print('95% of 600 orbits, middle x', np.percentile(O[:, 1, 0], [2.5, 97.5]).round(0), 'y', np.percentile(O[:, 1, 1], [2.5, 97.5]).round(0), 'vx', np.percentile((O[:, 2, 0] - O[:, 0, 0]) / (tt[2] - tt[0]), [2.5, 97.5]).round(2))
J = json.load(open(sys.argv[1])); X, Y = map(float, sys.argv[2:4]); L = lite.Lite(J, 'slow'); hh = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - X, h['y'] - Y)); c = L.track(hh); c.update(h=hh, delta=hh['delta'], key=('s0067_1_4', 'slow'), V=A.vest(J, hh)[0], known=None)
print('peak', round(hh['z'], 2), round(hh['x'], 1), round(hh['y'], 1), 'good', hh['good'], 'V est', c['V'], [x['V'] for x in t])
def show(n, T): q = link.fit(T); print(n, link.verdict(q), {k: round(float(q[k]), 4) for k in ('chi2', 'dof', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}); return q
show('S13+S27', t); show('S13+S67', [t[0], c]); show('S27+S67', [t[1], c]); show('all three', [*t, c])
r = np.random.default_rng(5); n = k = 0
for _ in range(400):                                      # third peak at random places in the widened box, same velocity
    y = dict(hh, x=r.uniform(448, 631), y=r.uniform(1518, 1620)); g = L.track(y); g.update(h=y, delta=y['delta'], key=('s0067_1_4', 'slow'), V=None, known=None); n += 1; k += link.verdict(link.fit([*t, g])) == 'LINK'
print(f'{k} of {n} random places inside the widened box would also have given one orbit for all three')
