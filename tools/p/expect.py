"""V expected in another sector from the two linked peaks. python tools/p/expect.py F M X Y F M X Y SECTOR ..."""
import sys, numpy as np, third
from lite import link, ephem, known
a = sys.argv; t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = third.cloud(t, 2); p = P[0]; T = known.mids()
def ph(tm):
    rho = 1 / p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = D.o0 + rho * u; w = rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u; X = link.propagate(x, w, D.t0, np.array([tm - rho / link.C]), link.PT[0], link.PP, link.MASS)[0, :3]; o = ephem.tess([tm])[0]; s = link.PP[int(round(tm - link.PT[0])), 0]; r, d = np.linalg.norm(X - s), np.linalg.norm(X - o); return float(known.vmag(0., .15, 0, r, d, np.linalg.norm(o - s))), r, d
for x in t: v, r, d = ph(sum(x['line'][k] for k in ('start', 'stop')) / 2); print(x['id'], 'V %.2f' % x['V'], 'H %.2f' % (x['V'] - v), 'r %.2f delta %.2f' % (r, d))
H = np.mean([x['V'] - ph(sum(x['line'][k] for k in ('start', 'stop')) / 2)[0] for x in t])
for s in a[9:]: v, r, d = ph(T[int(s)]); print(f'S{s}: r {r:.2f} delta {d:.2f} V expected {H + v:.2f}, flux {10**(-.4 * (H + v - .65 - 20.44)):.2f} e/s')
