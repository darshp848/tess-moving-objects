"""Test of cloud.py: found known objects; cloud from their TESS track against JPL places at other dates (seen from TESS)."""
import numpy as np, cloud as c
from search import known, orbit
for n, x, s, d in (('s0011_1_3', 962.7, 11, '2010 EU65'), ('s0011_1_3', 147., 11, '523682'), ('s0013_1_3', 1204, 13, '2022 OU15'), ('s0013_1_3', 954.2, 13, '2025 NP607'), ('s0013_1_3', 1078, 13, '55576')):
    t, h = c.track(n, x); S = c.cloud(s, t, n=2000); print(d, h['id'], 'z %.1f' % h['z'], 'r', c.pc(S['el']['r']))
    for q in (s, 27, 38, 39):
        T = known.tess(q); m = known.mids()[q] - 2457000 if q != s else S['t0']
        for a in ((-15, 0, 15) if q == s else (0,)):
            A = known.horizons(d, False, m + a - .2, m + a + .2, '1h')
            if A is None: print('  no JPL'); break
            ra, de = np.interp(m + a, A[0], A[1]), np.interp(m + a, A[0], A[2]); O = orbit.Orbits(S['bary'], S['jd'], min(S['jd'].min(), m + a + 2457000) - 3, max(S['jd'].max(), m + a + 2457000) + 3)
            r, e = known.unit2sky(O.seen(m + a + 2457000, T(m + a))[0]); X = np.array([(r - ra) * np.cos(np.radians(de)), e - de]) * 3600; M = np.median(X, 1); C = np.cov(X)
            if q == s: print('  %d %+d d: cloud minus JPL E %.1f N %.1f arcsec, sd %.1f %.1f, chi2 %.1f, V %.1f r %.1f' % (q, a, *M, *X.std(1), M @ np.linalg.solve(C, M), A[3][0], A[4][0]))
            else: print('  S%d: nearest orbit %.0f arcsec, cloud length %.1f deg, width %.0f arcsec' % ((q, np.hypot(*X).min()) + (orbit.region(O.seen(m + 2457000, T(m))[0])[0], orbit.region(O.seen(m + 2457000, T(m))[0])[1] * 3600)))
