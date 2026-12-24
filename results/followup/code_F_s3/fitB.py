"""Fit B = Fit A + my position of 27 Dec 2015 z (passed section A strictly). Also checks the 30 Oct 2017 places against it."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from fit0 import L, PTS, show
R = {r['image']: r for r in json.load(open(O.W / 'tgt_decam_A.json'))}
def pt(im, s): r = R[im]; return (r['mjd_mid'], s['ra'], s['dec'], .15, 'decam')
PTS['dec15'] = pt('c4d_151227_023318', R['c4d_151227_023318']['pass'][0])
PTS['oct17i'] = pt('c4d_171030_045329', R['c4d_171030_045329']['in_ellipse_all'][0]); PTS['oct17z'] = pt('c4d_171030_045528', R['c4d_171030_045528']['in_ellipse_all'][0])
json.dump(PTS, open(O.W / 'points.json', 'w'), indent=1)
F = json.load(open(O.W / 'fits0.json'))
for name, pts in (('B', ['oct18', 'nov18r', 'nov18g', 'sep17', 'dec15']), ('B+oct17', ['oct18', 'nov18r', 'nov18g', 'sep17', 'dec15', 'oct17i', 'oct17z']), ('ground7', None)):
    Fi = O.Fit(L if pts else [], [PTS[p] for p in (pts or ['oct18', 'nov18r', 'nov18g', 'sep17', 'dec15', 'oct17i', 'oct17z'])])
    if not pts: Fi.guess = O.Fit(L[:1]).guess
    s, cov = show(name, Fi); F[name] = dict(s=s.tolist(), cov=cov.tolist(), chi2=Fi.chi2, nres=Fi.nres)
    if name == 'B':
        for k in ('oct17i', 'oct17z'):
            p = PTS[k]; ra, de, cv, _ = O.predict(s, cov, np.array([p[0]]), 'decam')[0]; e, n = (p[1] - ra) * np.cos(np.radians(de)) * 3600, (p[2] - de) * 3600
            print('   Fit B predicts', k, 'measured minus predicted E %.2f N %.2f arcsec, predicted sd %.2f %.2f' % (e, n, np.sqrt(cv[0, 0]), np.sqrt(cv[1, 1])))
    if name == 'ground7':
        r = O.Fit(L, []).resid(s[None])[0]; print('   TESS lines against the ground-only orbit, residuals in sigma (pos E, rate E, pos N, rate N) x 2 sectors:', r.round(2))
json.dump(F, open(O.W / 'fits0.json', 'w'))
