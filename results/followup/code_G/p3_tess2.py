"""p3_tess2.py obs.json SECTOR CAM CCD TREF_BTJD : where the N-body ground+TESS(S13) fit of p3 (E's nbody.py, with its covariance, 300 draws) falls on another TESS CCD,
seen from TESS. Trimmed 0-based pixels of the survey (search/known.field WCS), speed in px/day. Independent of the parent's tess2.py (E's integrator, not code_F/nb)."""
import p3_env, sys, json, numpy as np, cloud as c
import p3_nbody_e as nb
from search import known, orbit
obs = json.load(open(sys.argv[1])); sec, cam, ccd = map(int, sys.argv[2:5]); tref = float(sys.argv[5]); f = nb.nfit('p3', obs); S = orbit.pack(f['fr'], nb.draws(f, 300), np.zeros(1)); O = known.tess(sec)
site = lambda j: np.asarray(O(j - 2457000)).reshape(3); t = tref + np.array([-5., 0., 5.]); P = c.places(S, list(t + 2457000), site); w = known.wcs_of(known.field(sec, cam, ccd)); XY = [known.sky2pix(w, ra, de) for ra, de in P]
X, Y = np.array(XY[1][0]), np.array(XY[1][1]); vx = (np.array(XY[2][0]) - np.array(XY[0][0])) / 10; vy = (np.array(XY[2][1]) - np.array(XY[0][1])) / 10
print('fit chi2 %.2f' % f['chi'], {a: round(v, 3) for a, v in f['el'].items()}); print('sector %d cam %d ccd %d BTJD %.3f: best fit RA %.5f Dec %.5f  x %.2f y %.2f  vx %.3f vy %.3f px/day' % (sec, cam, ccd, tref, P[1][0][0], P[1][1][0], X[0], Y[0], vx[0], vy[0]))
C = np.cov(np.array([X, Y])); ww, vv = np.linalg.eigh(C); print('draws %d: x %.1f +- %.1f, y %.1f +- %.1f; 1 sigma axes %.1f x %.1f px, long axis angle %.0f deg from +x; 95%% area %.0f px^2; vx %.3f +- %.3f, vy %.3f +- %.3f; share of draws on the CCD (0..2047) %.2f' % (len(X), X.mean(), X.std(), Y.mean(), Y.std(), np.sqrt(ww[1]), np.sqrt(ww[0]), np.degrees(np.arctan2(vv[1, 1], vv[0, 1])) % 180, np.pi * 5.99 * np.sqrt(ww[0] * ww[1]), vx.mean(), vx.std(), vy.mean(), vy.std(), ((X > 0) & (X < 2047) & (Y > 0) & (Y < 2047)).mean()))
json.dump(dict(sector=sec, cam=cam, ccd=ccd, tref=tref, best=[float(X[0]), float(Y[0]), float(vx[0]), float(vy[0])], mean=[float(X.mean()), float(Y.mean())], cov=C.tolist(), vx_sd=float(vx.std()), vy_sd=float(vy.std()), bary_state=S['bary'][0].tolist(), epoch_jd_tdb=float(S['jd'][0])), open(p3_env.W + 'tess_s%d.json' % sec, 'w'))
