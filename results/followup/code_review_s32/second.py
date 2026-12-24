"""Second image of 1 November 2018 (86 s, S9): not used in the reviewer's orbit. Predicted place from the DECam-only orbit, then measured."""
import json, numpy as np
from orb import *
import meas
a, h, h0 = meas.load('a_181101b.fits'); mjd = float(h.get('MJD-OBS', h0.get('MJD-OBS'))) + float(h.get('EXPTIME', h0.get('EXPTIME'))) / 2 / 86400
F = json.load(open('/home/user/data/fu/review_s32/fit3.json'))[0]; O = Orbit(F['state'], F['jd0'], span=(F['jd0'] - 2, F['jd0'] + 2)); jd, ob = site_obs(mjd); ra, de, _ = O.radec(jd, ob)
print('mid MJD %.6f predicted by DECam-only orbit RA %.6f Dec %.6f (helper predicted 74.088112 -3.548234)' % (mjd, ra, de))
r, d, k = meas.run('a_181101b.fits', ra, de, '1 Nov 2018 z 86 s second image')
# geocentre instead of site, to show the size of the site term
jd2, ob2 = site_obs(mjd, None); print('site term on this night: %.3f"' % (np.hypot((O.radec(jd2, ob2)[0] - ra) * np.cos(np.radians(de)), O.radec(jd2, ob2)[1] - de) * 3600))
json.dump([mjd, float(r), float(d)], open('/home/user/data/fu/review_s32/second.json', 'w'))
