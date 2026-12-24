"""Session G: is any ordinary orbit (e <= 0.35, 3.5 <= a <= 5.3 au) compatible with the S17 1-4 positions? s17_ordinary.py OBS.json
Step 1 (no fitting): with the sky place and rate of the free fit, scan distance D (1.5 to 9 au) and its rate finely and mark where the orbit is ordinary.
Step 2: at the ordinary nodes nearest in D to the free solution, and at a few others, refit place and rate (4 numbers) and give chi2. Functions from s17_held.py / s17_profile.py."""
import sys, json, math, numpy as np
from scipy.optimize import least_squares
import s17_held as Q
r0 = least_squares(Q.res, Q.pB, x_scale=[1, 1, .1, .1, 1e-3, 1e-5], xtol=1e-13, ftol=1e-13); c0 = float(2 * r0.cost); D0 = math.exp(r0.x[4]); print('free: chi2 %.2f, D %.4f au' % (c0, D0)); O = []
for D in np.arange(1.5, 9.01, .05):
    for Dd in np.arange(-.03, .0301, .0005):
        p = np.r_[r0.x[:4], math.log(D), Dd / D]; e = Q.el(p)
        if e['a'] > 0 and e['e'] <= .35 and 3.5 <= e['a'] <= 5.3: O.append((D, Dd, e['a'], e['e']))
O = np.array(O); print('ordinary nodes with the fitted sky rate:', len(O), ('D from %.2f to %.2f au' % (O[:, 0].min(), O[:, 0].max())) if len(O) else '')
# widest view: smallest e reachable at each D
for D in (3.0, 3.5, 4.0, D0, 4.5, 5.0, 6.0, 7.0, 8.0):
    b = min(((Q.el(np.r_[r0.x[:4], math.log(D), Dd / D]), Dd) for Dd in np.arange(-.03, .0301, .0005)), key=lambda v: v[0]['e'] if v[0]['a'] > 0 else 9); print('  D %.2f: least e %.3f (a %.2f, r %.2f)' % (D, b[0]['e'], b[0]['a'], b[0]['r']))
if len(O):
    k = np.argsort(abs(O[:, 0] - D0))[:1].tolist() + np.linspace(0, len(O) - 1, 6).astype(int).tolist(); best = None
    for j in sorted(set(k)):
        D, Dd = O[j, 0], O[j, 1]; f = lambda q: Q.res(np.r_[q, math.log(D), Dd / D]); r = least_squares(f, r0.x[:4], x_scale=[1, 1, .1, .1], max_nfev=30); e = Q.el(np.r_[r.x, math.log(D), Dd / D]); c = float(2 * r.cost); print('  node D %.2f dD %+.4f: chi2 %.0f after refit of place and rate; a %.2f e %.3f %s' % (D, Dd, c, e['a'], e['e'], '' if (e['e'] <= .35 and 3.5 <= e['a'] <= 5.3) else '(left the limits)'), flush=True)
        if best is None or c < best: best = c
    print('least chi2 among these ordinary nodes: %.0f against %.1f free' % (best, c0))
