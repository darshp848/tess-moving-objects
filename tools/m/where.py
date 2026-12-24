"""Where does the joint orbit of two peaks put the object in a given sector, edge or gap included?
  PYTHONPATH=tools/p:tools/c python where.py F1 MODE1 X1 Y1 F2 MODE2 X2 Y2 SECTOR [SECTOR ...]     run in a worktree of branch linker"""
import sys, numpy as np
a = sys.argv[1:]; sys.argv = ['x']
import third, ahead
from lite import link, known, ephem
ts = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (0, 4)]; q, D, P = third.cloud(ts, 300)
P = np.vstack([np.array(q['par']), P]); C = known.CLIGHT; GM = link.GM; k = int(round(D.t0 - link.PT[0])); sun = link.PP[k, 0]; sv = (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2
u = P[:, :1] * D.F[0] + P[:, 1:2] * D.F[1] + D.F[2]; X = D.o0 + u / P[:, 4:5]; V = (P[:, 2:3] * D.F[0] + P[:, 3:4] * D.F[1] + P[:, 5:6] * u) / P[:, 4:5]


def planets(t): return link.PP[int(round(t - link.PT[0]))]


def move(X, V, t0, t1, h=2.):
    """n-body leapfrog around the barycentre, planets from the table (daily)."""
    n = max(1, int(np.ceil(abs(t1 - t0) / h))); h = (t1 - t0) / n; M = np.asarray(known.MASS, float); x = X.copy(); v = V.copy(); t = t0
    def acc(x, t):
        B = planets(t); g = np.zeros_like(x)
        for m, b in zip(M, B): r = x - b; g -= m * r / (r**2).sum(1)[:, None]**1.5
        return g
    A = acc(x, t)
    for _ in range(n): v += A * h / 2; x += v * h; t += h; A = acc(x, t); v += A * h / 2
    return x, v


e = lambda x, v: 0
print('chi2 %.2f prob %.3f r %.2f a %.1f e %.3f i %.2f' % tuple(q[z] for z in ('chi2', 'prob', 'r', 'a', 'e', 'i')), 't0', D.t0, 'planet table', link.PP.shape, 'masses', np.shape(known.MASS))
for s in map(int, a[8:]):
    tm = float(known.mids()[s]); O = np.asarray(known.tess(s)(tm - 2457000)).ravel(); x, v = move(X, V, D.t0, tm); d = np.linalg.norm(x - O, axis=1); w = x - v * d[:, None] / C - O; ra, de = known.unit2sky((w / np.linalg.norm(w, axis=1)[:, None]).T); print(f'S{s} mid JD {tm}: RA {ra[0]:.3f} ({np.min(ra):.3f} to {np.max(ra):.3f}) Dec {de[0]:.3f} ({np.min(de):.3f} to {np.max(de):.3f}) r {np.linalg.norm(x[0] - planets(tm)[0]):.2f}')
    for c in (1, 2):
        for kk in (1, 2, 3, 4):
            z = ahead.cen(s, c, kk)
            if z is None: continue
            px, py = known.sky2pix(z[0], ra, de); near = (px > -300) & (px < 2348) & (py > -300) & (py < 2348)
            if near.any(): print(f'   {c}-{kk}: x {px[0]:.0f} ({px.min():.0f} to {px.max():.0f}) y {py[0]:.0f} ({py.min():.0f} to {py.max():.0f}); on the CCD {((px > 0) & (px < 2047) & (py > 0) & (py < 2047)).mean():.0%}')
