"""One tile, old and new search code on the same cube: times by step and largest differences.  TESS_FAST=1 python -m speed.test_tile DIR MODE X0 Y0"""
import sys, time, numpy as np
from search import stack, geom, fast
d, mode, x0, y0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fast.slib(); stack.L.omp_set_num_threads(1); F = stack.Field(d, mode); T = F.tile(x0, y0); np.array(F.N[:, y0:y0 + 1]).sum()
def tm(f, *a): t = time.time(); r = f(*a); return r, time.time() - t
(par, ng), a = tm(geom.tracks, T, F.cfg); (p2, _), b = tm(fast.tracks, T, F.cfg); print(mode, 'tracks', len(par), f'old {a:.2f} new {b:.2f} s, max diff', np.abs(par - p2).max())
r = {}
for s in (1, -1):
    fast.noise(F, T, par, s, x0, y0, 0., 1600, 5)
    (m2, sd2, n2, b2), b = tm(fast.noise, F, T, par, s, x0, y0, 0.); (m1, sd1, n1, b1), a = tm(stack.noise, F, T, par, s, x0, y0, 0.); print(f'noise old {a:.2f} new {b:.2f} s', m2 - m1, sd2(10.) - sd1(10.), n1 == n2)
    dmin = float(.25 * np.percentile(b1.sum(1), 90)); wt = np.ascontiguousarray(1 / sd1(np.hypot(par[:, 3], par[:, 4])), 'f4'); (Z, idx, bd), a = tm(stack.stack, F, x0, y0, par, T, s, dmin, wt); o = stack.order(par); _, b = tm(stack.plan, F, T, par[o], s); print(f'grid stage {a:.2f} s, of that plan {b:.2f}')
    yy, xx = np.where((Z == stack.maximum_filter(Z, 9)) & (idx >= 0) & (Z >= 6)); q = par[idx[yy, xx]]
    B, b = tm(fast.refine, F, T, q, s, np.c_[x0 + xx, y0 + yy]); A, a = tm(lambda: [stack.refine(F, T, u, s, (x0 + x, y0 + y), F.cfg['dv']) for u, x, y in zip(q, xx, yy)]); dd = np.array([abs(u[1] - v[1]) for u, v in zip(A, B)]); dp = np.array([np.abs(np.array(u[0]) - v[0])[:2].max() for u, v in zip(A, B)])
    print(f'refine {len(q)} peaks old {a:.2f} new {b:.2f} s, max diff score {dd.max():.2e} place {dp.max():.2e}, over 1e-3: {(dd > 1e-3).sum()}')
