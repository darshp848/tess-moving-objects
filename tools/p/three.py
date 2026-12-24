"""One orbit for three or more sectors. python tools/p/three.py F M X Y  F M X Y  F M X Y ..."""
import sys, numpy as np, lite, third, link_all as A
from lite import link
a = sys.argv; T = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in range(1, len(a), 4)]; T.sort(key=lambda t: t['line']['start']); q = link.fit(T); print({k: round(q[k], 3) for k in ('chi2', 'dof', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}, 'sigma per track', np.round(q['rms_sigma'], 2)); D = link.Data(T); p = np.array(q['par']); w = D.pred(p)
for i, t in enumerate(T):
    s = D.slices[i]; W, f = D.W[i]; x = D.t[s] - D.t[s].mean(); R = np.polyfit(x, w[s] * link.AS, 1); L = t['line']; print(t['id'], 'z', t['z'], 'peak minus orbit: place %.1f, %.1f arcsec, rate %.2f, %.2f arcsec/day' % (-R[1][0], -R[1][1], L['rate_ra'] - R[0][0], L['rate_dec'] - R[0][1]), '| mean speed on the orbit %.2f px/day, of the peak %.2f' % (np.hypot(*R[0]) / 21, np.hypot(L['rate_ra'], L['rate_dec']) / 21), '| in-sector distance %.1f' % t['delta'])
