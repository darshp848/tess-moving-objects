"""Extra test, not asked for by the task: images that are in neither of G's lists. My ground-only orbit predicts a place with an
error; the Legacy Surveys viewer is asked which exposures cover it. No pixel is read here. Usage: predict_extra.py obj UTCdate [UTCdate ...]"""
import sys, os, json, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit, fit_orbit, find_exposures
obj = sys.argv[1]
O = json.load(open(HERE + f'my_orbit_{obj}.json')); x = np.array(O['state']); cov = np.array(O['cov'])
for d in sys.argv[2:]:
    t = np.array([Time(d, scale='utc').jd]); ra, de, sa, sd = fit_orbit.predict_cov(x, cov, t)
    print(obj, d, 'predicted %.5f %.5f, 1 sigma %.2f x %.2f arcsec (RA*cosDec, Dec)' % (ra, de, sa, sd))
    for layer in ('ls-dr10', 'ls-dr11'):
        rows = find_exposures.listing(ra, de, layer)
        tag = 'c4d_' + d[2:4] + d[5:7]
        print('  ', layer, 'listed', len(rows or []), [q for q in (rows or []) if q[6].startswith(tag)])
