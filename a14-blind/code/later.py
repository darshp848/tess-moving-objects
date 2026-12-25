"""Comparison at the very end, not part of the test: the family at the peak against the accepted positions of 2021."""
from family import *; F = Family(); P = [l.split('|') for l in open(HERE + '/TMOA14-report-2.psv') if '|2021-' in l]; j = json.load(open(HERE + '/sums.json'))['clean']['near_accepted']
for t in np.arange(-1, 1.01, .1):
    o = []
    for p in P: jd, O = observer([p[5]], [p[4]]); N = sky(F.X + t * F.second, F.ep, jd, O)[:, 0]; o.append(diff(float(p[6]), float(p[7]), CubicSpline(F.s, N[:, 0])(j['s']), CubicSpline(F.s, N[:, 1])(j['s']))[0])
    print('t %+.1f' % t, [tuple(np.round(v, 2)) for v in o])
