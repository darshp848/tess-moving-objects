"""Places predicted by the reviewer's orbit (4 DECam + 2 TESS) on DECam nights that no test has used."""
import json, sys, numpy as np
from orb import *
D = '/home/user/data/fu/review_s32/'; F = json.load(open(D + 'orbit_all.json')); C = np.array(F['cov']); rng = np.random.default_rng(5)
ORB = [Orbit(s, F['jd0'], span=(2458380., 2458790.)) for s in [np.array(F['state'])] + list(rng.multivariate_normal(F['state'], C, 30))]
def at(mjd):
    jd, ob = site_obs(mjd); P = np.array([o.radec(jd, ob)[:2] for o in ORB]); d = (P[1:] - P[0]) * 3600 * [np.cos(np.radians(P[0, 1])), 1]; return P[0, 0], P[0, 1], d.std(0)
if __name__ == '__main__':
    from astropy.time import Time
    for n, iso, half in (('c4d_181005_065524 g', '2018-10-05T06:55:24', 41), ('c4d_181005_065715 r', '2018-10-05T06:57:15', 20), ('c4d_181005_070501 r', '2018-10-05T07:05:01', 21.5), ('c4d_181005_070613 g', '2018-10-05T07:06:13', 35.5), ('c4d_181007_070451 ?', '2018-10-07T07:04:51', 30), ('c4d_181007_080649 ?', '2018-10-07T08:06:49', 30), ('c4d_191008_090544 r', '2019-10-08T09:05:44', 20.5)):
        m = Time(iso, scale='utc').mjd + half / 86400; r, d, s = at(m); print('%s mid MJD %.6f  RA %.6f Dec %.6f  spread %.2f" x %.2f"' % (n, m, r, d, *s))
