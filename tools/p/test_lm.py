"""Compiled fit against link.lm on real pairs: same chi-square, same orbit?"""
import json, sys, time, numpy as np, desk
from desk import link
R = json.load(open(sys.argv[1])); P = R['peaks']; d = []; ta = tb = 0
for r in [r for r in R['links'] if r['kind'] in ('real', 'rev')]:
    D = link.Data([P[r['na']], P[r['nb']]]); p0 = np.array(r['par'])
    for f in (1., 1.1, .85):                       # start at the solution and away from it
        p = p0 * [1, 1, 1, 1, f, 1]; t = time.time(); a = link.lm(D, p.copy(), 15); ta += time.time() - t; desk.fast_lm(D, p.copy(), 1); t = time.time(); b = desk.fast_lm(D, p.copy(), 15); tb += time.time() - t; d.append((a[1], b[1], 1 / a[0][4], 1 / b[0][4]))
d = np.array(d); same = abs(d[:, 0] - d[:, 1]) < .01; print(len(d), 'fits; chi-square equal to 0.01 in', same.sum(), '; largest distance difference there', abs(d[same, 2] - d[same, 3]).max().round(5), 'au; verdict-relevant differences', int(((d[:, 0] < 16) != (d[:, 1] < 16)).sum()), f'; {ta/len(d)*1e3:.1f} ms and {tb/len(d)*1e3:.1f} ms'); print(d[~same][:8].round(3))
