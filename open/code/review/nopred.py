"""Reviewer test 3c: how well do the earlier ground places ALONE (no TESS term) predict a later image, against the prediction with TESS?
nopred.py NO OBS.json MJD   A source found inside the small TESS-based region then ties the ground object to TESS by the ratio of the two areas."""
import sys, json, numpy as np, cloud, orbfit
no, obsf, m = sys.argv[1], sys.argv[2], float(sys.argv[3]); obs = [tuple(o[:5]) for o in json.load(open(obsf))]; C = cloud.Cloud(no, n=3000, span=80); f0 = orbfit.fit(C, obs); a = orbfit.where(f0, [m], ['decam'], n=800)[0]
for prior in (2., 0.):
    f = orbfit.fit(C, obs, f0['p'], tess=0, prior=prior, it=40); b = orbfit.where(f, [m], ['decam'], n=800)[0]
    print(no, 'at MJD %.3f: with TESS 1 sigma %.1f x %.1f arcsec; ground alone (prior %g) %.0f x %.0f arcsec; area ratio %.1e; draws kept (bound) %d' % (m, a[2], a[3], prior, b[2], b[3], a[2] * a[3] / max(b[2] * b[3], 1e-9), len(b[4])))
