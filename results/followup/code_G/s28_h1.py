"""Session G: hypothesis H1 for the S28 1-3 z 14.9 peak: orbit from the TESS track + one DECam place, predicted places on other nights (no pixels read here).
s28_h1.py OBS.json : OBS = [[mjd_utc_mid, ra, dec, sigma_arcsec, name], ...]. Prints, for every viewer exposure at the predicted place, the place and its 1 sigma ellipse."""
import os, sys, json, pickle, numpy as np
os.environ['TESS_KNOWN_CACHE'] = '/root/work/g_b/cache'
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import cloud as c
W = '/root/work/g_b28/'; c.PEAKS = {'d1': ('s0028_1_3', 1479.7, 28)}; c.R = W + 'known/'
import link_ground as l, follow_pair as F, archives as A, pix
l.D = W; l.ALL = c.PEAKS; pix.D = W + 'img/'
obs = json.load(open(sys.argv[1])); S, im = pickle.load(open(W + 'd1.pkl', 'rb')); o = [x[:3] for x in obs]; sg = np.array([x[3] for x in obs])
ra0, de0 = im[0][3]; d = np.hypot((ra0 - obs[0][1]) * np.cos(np.radians(obs[0][2])), de0 - obs[0][2]) * 3600; j = np.argsort(d)[:40]; print('cloud samples nearest H1: %.0f to %.0f arcsec' % (d[j[0]], d[j[-1]]))
p0, ch, el, g, C, r = F.fitset('d1', o, S['p'][j], sg); print('fit chi2 %.2f' % ch, {a: round(v, 3) for a, v in el.items()}, 'ground residuals', np.round(r, 2).tolist())
L = pix.lst(obs[0][1], obs[0][2]); nights = sorted({i[4:10] for i in L}); print('viewer nights at H1:', nights)
def mjd_of(n):
    from astropy.time import Time
    dd, s = A.decam_sec(n); return Time('20%s-%s-%s' % (dd[:2], dd[2:4], dd[4:6]), scale='utc').mjd + (s + 45) / 86400
T = [59123.1, 59153.1, 59184.1, 59488.1, 59536.1, 59799.3, 59881.1, 60201.1, 60558.1, 58757.1, 58000.1]; P, _ = F.places('d1', g, p0, C, T); out = []
for t, (ra, de) in zip(T, P):
    cd = np.cos(np.radians(de[0])); V = np.cov(np.array([(ra - ra[0]) * cd, de - de[0]]) * 3600); w = np.sqrt(np.linalg.eigvalsh(V)); out.append((t, float(ra[0]), float(de[0]), float(w[1]), float(w[0]))); print('  MJD %.1f: RA %.5f Dec %.5f  1 sigma %.0f x %.0f arcsec  (95%% area %.0f sq arcsec)' % (t, ra[0], de[0], w[1], w[0], np.pi * 5.99 * w[0] * w[1]))
pickle.dump((p0, C, el, out), open(W + 'h1_fit.pkl', 'wb'))
