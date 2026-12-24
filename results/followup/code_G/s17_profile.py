"""Session G: which distances and radial speeds fit the S17 1-4 positions? s17_profile.py OBS.json OUT.json
Grid over topocentric distance D and its rate; at each node the place and rate on the sky (4 numbers) are fitted to the ZTF positions + TESS track (n-body, nb.py).
Parametrisation of the start state as in worker B's arc.py (place, rate, ln D, rate of D / D at the reference time); everything after that is my code.
Gives chi2 over the grid with a, e of each node, the free minimum, and the best node with an ordinary orbit (e <= 0.35, 3.5 <= a <= 5.3), refined by a local fit held to those limits."""
import sys, json, math, numpy as np
sys.path.insert(0, '../code_F'); sys.path.insert(0, '/root/work/g_s17/b')
import nb, arc
from scipy.optimize import least_squares
from astropy.time import Time
import s17_orbit as S
obs = json.load(open(sys.argv[1])); d = json.load(open('/root/work/g_s17/b/s0017_1_4_1315_548_arc.json')); P = arc.Path(d['start']); pB = np.array(d['windows'][2]['best']); t0u = Time(P.t0, format='mjd', scale='utc').tdb.mjd; F = S.Fit(obs, t0u)
def state(p):
    X, V, D = P.state(p[None]); ep = t0u - D[0] / arc.C; sp, sv = nb.bodyv(10, ep); return np.r_[X[0] + sp, V[0] + sv], ep, X[0], V[0]
def res(p):
    y, ep, _, _ = state(p); f = nb.integrate(y[:3], y[3:], ep, np.r_[F.t, ep], rtol=1e-9); a, dd, _ = nb.observe(f, F.t, F.ob); return np.r_[((a - F.ra + 180) % 360 - 180) * np.cos(np.radians(F.de)) * 3600 / F.sg, (dd - F.de) * 3600 / F.sg]
def el(p): _, _, X, V = state(p); return nb.elements(X, V)
def node(D, Dd, p4):
    f = lambda q: res(np.r_[q, math.log(D), Dd / D]); r = least_squares(f, p4, x_scale=[1, 1, .1, .1], max_nfev=25); return r.x, float(2 * r.cost)
r0 = least_squares(res, pB, x_scale=[1, 1, .1, .1, 1e-3, 1e-5], xtol=1e-13, ftol=1e-13); e0 = el(r0.x); print('free: chi2 %.2f  D %.4f au, dD/dt %.5f au/d' % (2 * r0.cost, math.exp(r0.x[4]), r0.x[5] * math.exp(r0.x[4])), {k: round(float(v), 4) for k, v in e0.items()}, flush=True)
G = []; best = None
for D in np.arange(1.6, 6.21, .2):
    p4 = r0.x[:4].copy()
    for Dd in np.arange(-.024, .0241, .003):
        q, c = node(D, Dd, p4); e = el(np.r_[q, math.log(D), Dd / D]); ordinary = e['a'] > 0 and e['e'] <= .35 and 3.5 <= e['a'] <= 5.3; G.append(dict(D=float(D), Dd=float(Dd), chi2=c, a=float(e['a']), e=float(e['e']), i=float(e['i']), r=float(e['r']), ordinary=bool(ordinary)))
        if ordinary and (best is None or c < best[0]): best = (c, np.r_[q, math.log(D), Dd / D], e)
    row = [g for g in G if abs(g['D'] - D) < 1e-6]; m = min(row, key=lambda g: g['chi2']); o = [g for g in row if g['ordinary']]; print('D %.1f: least chi2 %.0f (a %.1f e %.2f)' % (D, m['chi2'], m['a'], m['e']), '| ordinary nodes %d, least chi2 %s' % (len(o), '%.0f' % min(g['chi2'] for g in o) if o else '-'), flush=True)
out = dict(free=dict(chi2=float(2 * r0.cost), elements={k: float(v) for k, v in e0.items()}), grid=G)
if best:
    def f(p):
        e = el(p); a = e['a'] if e['a'] > 0 else 1e3; return np.r_[res(p), 100 * max(e['e'] - .35, 0), 100 * max(3.5 - a, 0), 100 * max(a - 5.3, 0)]
    r = least_squares(f, best[1], x_scale=[1, 1, .1, .1, 1e-2, 1e-4], max_nfev=150); c = float((res(r.x) ** 2).sum()); e = el(r.x); print('ORDINARY (e <= 0.35, a 3.5 to 5.3): best grid node chi2 %.0f, after local fit %.1f' % (best[0], c), {k: round(float(v), 3) for k, v in e.items()}, '| free %.1f, difference %.1f' % (2 * r0.cost, c - 2 * r0.cost)); out['ordinary'] = dict(chi2=c, elements={k: float(v) for k, v in e.items()}); rr = res(r.x); n = F.n; N = len(F.t); print('   its residuals: ground E', np.round(rr[:n] * F.sg[:n], 1).tolist(), 'N', np.round(rr[N:N + n] * F.sg[:n], 1).tolist())
json.dump(out, open(sys.argv[2], 'w'))
