"""Reviewer test 6: how much of the bound radial speeds did the orbit cloud leave out before its repair (00:57 UTC)?
Before: radial speed drawn in +-1.02 escape speed about the observer; after: about the Sun. The share cut off at one edge is |V0.n| / (2 x 1.02 escape speed)."""
import sys, numpy as np, cloud
for no in sys.argv[1:]:
    C = cloud.Cloud(no, n=500); m = C.m; v = float(m.V0 @ m.n); out = []
    for d in (5., 10., 40.):
        ve = np.sqrt(2 * cloud.GM / np.linalg.norm(m.R0 + d * m.n)); out.append('%g au: %.0f%%' % (d, 100 * abs(v) / (2.04 * ve)))
    print(no, C.o['name'], 'observer speed along the line of sight %.4f au/day (%.1f km/s); share of radial speeds cut off at' % (v, v * 1731.46), ', '.join(out), '; cloud r', C.pc('r'))
