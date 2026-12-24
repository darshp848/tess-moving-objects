import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from astropy.time import Time
F = json.load(open(O.W / 'fits0.json'))
dates = ['2013-10-01', '2014-10-01', '2015-10-01', '2016-10-01', '2017-10-01', '2018-10-04', '2019-10-01', '2020-10-06', '2021-10-01', '2022-08-26', '2022-10-01', '2023-10-01', '2024-10-01', '2025-10-01', '2026-12-25']
mjd = Time(dates).mjd
for k in ('tess2', 'tess2+2018', 'tess2+2018+sep17'):
    s, cov = np.array(F[k]['s']), np.array(F[k]['cov']); print(k)
    for d, (ra, de, cv, r) in zip(dates, O.predict(s, cov, mjd, None)):
        w, v = np.linalg.eigh(cv); print('  %s RA %.5f Dec %.5f  1 sigma %.1f x %.1f arcsec  delta %.2f' % (d, ra, de, np.sqrt(w[1]), np.sqrt(w[0]), r))
