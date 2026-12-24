"""Session G: barycentric elements of our orbits at a given epoch (for comparison with papers that publish barycentric elements), and the distance from the Sun on given dates.
bary_el.py FIT.json MJD_TDB [MJD,MJD,...]"""
import sys, json, numpy as np
sys.path.insert(0, '../code_F'); import nb
F = json.load(open(sys.argv[1])); y = np.array(F['state']); ep = F['epoch_mjd_tdb']; t = float(sys.argv[2]); ts = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else []
f = nb.integrate(y[:3], y[3:], ep, np.r_[t - 1, t + 1, ep] if not ts else np.r_[t - 1, t + 1, ep, ts], rtol=1e-11); X = f([t])[0]; V = (f([t + .05])[0] - f([t - .05])[0]) / .1
mu = nb.K2 * sum(m for _, m in nb.BOD); e = nb.elements(X, V, mu); print('barycentric at MJD %.1f TDB:' % t, {k: round(float(v), 4) for k, v in e.items()})
sp, sv = nb.bodyv(10, t); h = nb.elements(X - sp, V - sv); print('heliocentric at the same date:', {k: round(float(v), 4) for k, v in h.items() if k in ('a', 'e', 'i', 'q')})
for x in ts: print('   MJD %.0f: distance from the Sun %.2f au, from the barycentre %.2f au' % (x, np.linalg.norm(f([x])[0] - nb.body(10, x)), np.linalg.norm(f([x])[0])))
