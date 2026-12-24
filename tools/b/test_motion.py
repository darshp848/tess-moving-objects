"""Test of motion mode: feed only position, rate and direction at one time, compare with JPL afterwards.
Rates are differenced astrometric positions over +-6 days, with +-1% rate and +-0.5 deg direction allowed."""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archives import jpl_radec, search_motion, exposures_known
W = ('ztf', 'ps1', 'decam', 'skymapper'); days = 40.
for name, t0 in [a.split('@') for a in sys.argv[1:]]:
    t0 = float(t0); p, q, m = jpl_radec(name, [t0 - 6, t0, t0 + 6])[[0, 2, 1]]
    cd = math.cos(math.radians(m[1])); dx, dy = (q[0] - p[0]) * cd * 3600, (q[1] - p[1]) * 3600
    rate, pa = math.hypot(dx, dy) / 288, math.degrees(math.atan2(dx, dy)) % 360
    rows, fam = search_motion(m[0], m[1], t0, rate, pa, None, days, rate * .01, .5)
    rows = [x for x in rows if x['archive'] in W]
    true = {(x['archive'], x['image']): x for x in exposures_known(name, t0 - days, t0 + days) if x['archive'] in W}
    mine = {(x['archive'], x['image']): x for x in rows}; both = [k for k in true if k in mine]
    print(f'{name}: {rate:.2f}"/h, {len(fam)} orbits r {min(f[0] for f in fam):.1f}-{max(f[0] for f in fam):.1f}, listed {len(mine)}, true {len(true)}, in common {len(both)}')
    for a, b in ((0, 5), (5, 15), (15, 40)):
        z = [(math.hypot((mine[k]['ra'] - true[k]['ra']) * cd, mine[k]['dec'] - true[k]['dec']) * 3600, mine[k]['spread']) for k in both if a <= abs(mine[k]['mjd'] - t0) < b]
        if z: z = np.array(z); print(f'  {a:2d}-{b} d: {len(z)} images, error median {np.median(z[:,0]):.1f}" max {z[:,0].max():.1f}", stated spread median {np.median(z[:,1]):.1f}", inside {np.mean(z[:,0] <= z[:,1] + 1):.2f}')
