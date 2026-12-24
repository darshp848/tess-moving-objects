"""Leave-out test with the reviewer's positions: fit some seasons, predict the others."""
import json, sys, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import eph
from scipy.optimize import least_squares
W = '/home/user/work/fu_review/'
M = [m for m in json.load(open(W + 'meas.json')) if 'ra' in m]; S0 = np.array(json.load(open(W + 'myorbit.json'))['state_bary_icrf_au_aud']); T0 = 2458395.5
obs = [eph.site_bary(m['mjd_header_mid']) for m in M]; ra = np.array([m['ra'] for m in M]); de = np.array([m['dec'] for m in M]); sg = np.array([max(m['pos_err_arcsec'], 0.03) for m in M]); yr = np.array([int(m['image'][4:6]) for m in M])
def res(s, k):
    p = np.array(eph.places(s, T0, [obs[i] for i in k])); return np.r_[(p[:, 0] - ra[k]) * np.cos(np.radians(de[k])) * 3600, (p[:, 1] - de[k]) * 3600]
out = {}
for name, drop in (('without 2015 and 2016', (15, 16)), ('without 2020', (20,)), ('2018 only', (15, 16, 19, 20))):
    k = np.where(~np.isin(yr, drop))[0]; j = np.where(np.isin(yr, drop))[0]
    f = least_squares(lambda s: res(s, k) / np.r_[sg[k], sg[k]], S0, x_scale=np.r_[[1, 1, 1], [1e-4] * 3], max_nfev=40)
    cov = np.linalg.inv(f.jac.T @ f.jac); r = res(f.x, j); n = len(j)
    # prediction scatter from the covariance
    dr = np.random.default_rng(2).multivariate_normal(f.x, cov, 40); pr = np.array([res(d, j) for d in dr]); sd = pr.std(0)
    out[name] = [dict(image=M[i]['image'], miss_ra=float(r[q]), miss_dec=float(r[q + n]), sig_ra=float(sd[q]), sig_dec=float(sd[q + n])) for q, i in enumerate(j)]
    print(name, 'fit to', len(k), 'images, chi2 %.1f' % (2 * f.cost))
    for x in out[name]: print('   %s  predicted minus measured: %+.2f %+.2f arcsec  (1 sigma of prediction %.2f %.2f)' % (x['image'], x['miss_ra'], x['miss_dec'], x['sig_ra'], x['sig_dec']))
json.dump(out, open(W + 'loo.json', 'w'), indent=1)
