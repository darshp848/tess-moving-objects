"""Reviewer, C25: (a) orbit through the S47 track and the Mt Lemmon place of 5 Jan 2022 only; where it puts the object for TESS in S46 against the three S46 points;
(b) the motion that orbit gives at Mt Lemmon; (c) the same with distance held fixed: which distances fit the S47 track and the ground place, and what S46 says to each."""
import sys, json, numpy as np, cloud, orbfit
from search import orbit, known
S = sys.argv[1]; ob = json.load(open(S + '/work/c25/obs1.json')); g1 = [tuple(o) for o in ob if o[4] == 'i52']; t46 = [o for o in ob if o[4] != 'i52']; C = cloud.Cloud('C25', n=3000, span=80); O46 = known.tess(46)
def s46(P):
    Sx = orbit.pack(C.fr, P, np.zeros(len(P))); jd = [cloud.tdb(o[0]) for o in t46]; Q = orbit.Orbits(Sx['bary'], Sx['jd'], min(jd) - 5, max(jd + [cloud.tdb(g1[0][0])]) + 30); out = []
    for o, j in zip(t46, jd):
        ra, de = known.unit2sky(Q.seen(j, O46(j - 2457000))[0]); out.append([((ra[0] - o[1] + 180) % 360 - 180) * np.cos(np.radians(o[2])) * 3600, (de[0] - o[2]) * 3600])
    return np.array(out).round(1)
def motion(f):
    m = g1[0][0]; w = orbfit.where(f, [m - 1 / 48, m + 1 / 48], ['i52', 'i52'], n=300); return ((w[1][0] - w[0][0]) * np.cos(np.radians(w[0][1])) * 3600, (w[1][1] - w[0][1]) * 3600)
f0 = orbfit.fit(C, []) if False else None
f = orbfit.fit(C, g1); print('S47 track + Mt Lemmon place: chi2 %.2f (ground %.2f, S47 %.2f) p %.3f' % (f['chi'], f['chi_ground'], f['chi_tess'], f['prob']), f['el']); print('  orbit minus S46 points (E, N arcsec; start, middle, end of S46):', s46(f['p'][None]).tolist()); print('  motion at Mt Lemmon, arcsec/hour E, N: %.2f %.2f' % motion(f))
P = orbfit.draws(f, 300); R = np.array([s46(p[None]) for p in P[:150]]); print('  spread of that prediction in S46 (1 sigma, arcsec):', R.std(0).round(1).tolist())
# S47 alone: where is the cloud at the Mt Lemmon time, and how does it move
ra, de = C.places(g1[0][0], 'i52'); c = np.cos(np.radians(g1[0][2])); x = np.c_[(ra - g1[0][1]) * c, de - g1[0][2]] * 3600; ra2, de2 = C.places(g1[0][0] + 1 / 24, 'i52'); v = np.c_[(ra2 - ra) * c, de2 - de] * 3600
print('S47 cloud alone at the Mt Lemmon time: cloud minus source, median %.1f %.1f arcsec, 1 sigma %.1f %.1f; motion %.2f %.2f +- %.2f %.2f arcsec/hour' % (*np.median(x, 0), *x.std(0), *np.median(v, 0), *v.std(0)))
d = np.exp(C.p[:, 4]); print('cloud distance from TESS (au) 2.5, 50, 97.5%:', np.percentile(d, [2.5, 50, 97.5]).round(2).tolist())
for lo, hi in ((2, 3.5), (3.5, 4.5), (4.5, 5.2), (5.2, 6), (6, 8), (8, 15), (15, 200)):
    k = (d >= lo) & (d < hi)
    if k.sum() > 5: r = np.hypot(*x[k].T); print('  members at %g to %g au: %d; nearest to the source %.1f arcsec, median %.0f; motion %.1f %.1f' % (lo, hi, k.sum(), r.min(), np.median(r), *np.median(v[k], 0)))
