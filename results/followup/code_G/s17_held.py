"""Session G: which distances and radial speeds fit the S17 1-4 positions? s17_held.py OBS.json
(Functions as in s17_profile.py.) Best ordinary orbit by a penalised fit from several starts. Grid text of s17_profile:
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

if __name__ == '__main__':
    r0 = least_squares(res, pB, x_scale=[1, 1, .1, .1, 1e-3, 1e-5], xtol=1e-13, ftol=1e-13); c0 = float(2 * r0.cost); print('free chi2 %.2f' % c0, flush=True); best = None
    def f(p):
        e = el(p); a = e['a'] if e['a'] > 0 else 1e3; return np.r_[res(p), 1000 * max(e['e'] - .35, 0), 1000 * max(3.5 - a, 0), 1000 * max(a - 5.3, 0)]
    for D in (2.6, 3.0, 3.4, 3.8, 4.144, 4.5, 5.0):
        for g in (-.004, 0., .004):
            p = r0.x.copy(); p[4] = math.log(D); p[5] = g / D
            try: r = least_squares(f, p, x_scale=[1, 1, .1, .1, 1e-2, 1e-4], max_nfev=120)
            except Exception as x: print('start', D, g, 'failed', str(x)[:60]); continue
            e = el(r.x); c = float((res(r.x) ** 2).sum()); okk = e['a'] > 0 and e['e'] <= .3501 and 3.499 <= e['a'] <= 5.301; print('start D %.2f dD %+.3f -> chi2 %.0f a %.2f e %.3f i %.1f r %.2f D %.2f %s' % (D, g, c, e['a'], e['e'], e['i'], e['r'], math.exp(r.x[4]), 'ordinary' if okk else 'NOT inside the limits'), flush=True)
            if okk and (best is None or c < best[0]): best = (c, r.x, e)
    if best:
        rr = res(best[1]); n = F.n; N = len(F.t); print('BEST ORDINARY: chi2 %.0f against %.1f free' % (best[0], c0), {k: round(float(v), 3) for k, v in best[2].items()}); print('   residuals ground E', np.round(rr[:n] * F.sg[:n], 1).tolist(), 'N', np.round(rr[N:N + n] * F.sg[:n], 1).tolist(), '| TESS E', np.round(rr[n:N] * 6, 0).tolist())
        json.dump(dict(free_chi2=c0, ordinary_chi2=best[0], elements={k: float(v) for k, v in best[2].items()}), open('/root/work/g_s17/held.json', 'w'))
