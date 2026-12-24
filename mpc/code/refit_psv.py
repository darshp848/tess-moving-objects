"""Last check: read the draft files themselves, fit one orbit to what stands in them, print rms and elements (needs orb.py and de440s.bsp)."""
import sys, glob, numpy as np, orb
from datetime import datetime
for o, ep in (('A19', 2458530.5), ('A27', 2458395.5), ('A32', 2458890.5)):
    rows = []
    for f in sorted(glob.glob(f'{sys.argv[1]}/{o}_*.psv')):
        for l in open(f):
            if not l.startswith('|TMOA'): continue
            v = l.rstrip('\n').split('|'); m = (datetime.fromisoformat(v[5][:-1]) - datetime(1858, 11, 17)).total_seconds() / 86400; s = np.hypot(float(v[8]), float(v[9])) / 2**.5
            p, jd = orb.site_ctio(m) if v[4] == 'W84' else orb.site_obs(m, -155.46891, 19.82525, 4204); rows.append((jd[0], p[0], float(v[6]), float(v[7]), s))
    F = orb.Fit(rows, ep); X, c = F.best(dists=(20, 25, 36)); e = orb.elements(X, ep); r = F.res(X); d = np.r_[r[1][0], r[2][0]]
    print(o, len(rows), 'positions, chi2 %.1f, rms %.3f, largest %.3f arcsec' % (c, np.sqrt((d**2).mean()), abs(d).max()), {k: round(float(x), 4) for k, x in e.items()}, F.tries)
