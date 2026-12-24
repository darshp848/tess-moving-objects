"""Session F: fit one orbit to the TESS track of p1 and the ground places given in OBS; print elements and predictions."""
import sys, json, pickle, numpy as np, cloud as c, t8, fit as F, predict3 as p3
from search import orbit, known
W = t8.W
def run(pk, G, tag, start_branch='F N- R+', expo0='c4d_191114'):
    nm, x, sec = c.PEAKS[pk]; T = t8.Track(sec, c.track(nm, x)[0]); out, R = pickle.load(open(W + f'link_{pk}_{expo0}.pkl', 'rb')); o = out[start_branch]; jd0 = 2457000 + T.t0
    # start: a family orbit through the first candidate, moved to jd0
    k = 0; O = orbit.Orbits(o['bary'][k:k + 1], o['jd'][k:k + 1], jd0 - 10, jd0 + 10, h=1.); i = int(np.argmin(np.abs(O.t - jd0))); x0 = np.r_[O.X[i][:, 0], O.V[i][:, 0]]; jd0 = float(O.t[i])
    obs = F.tess_obs(T) + [F.ground_obs(m, a, d, s, t) for (m, a, d, s, t) in G]; f = F.Fit(obs, jd0); f.solve(x0); r = f.report(); r['ground'] = [dict(mjd_mid_utc=m, ra=a, dec=d, sig=s, tag=t) for (m, a, d, s, t) in G]
    print(tag, 'chi2 %.2f dof %d p %.3f; ground chi2 %.2f for %d places' % (r['chi2'], r['dof'], r['p'], r['chi2_ground'], r['n_ground']))
    print('  elements', {k_: '%.4f +- %.4f' % tuple(v) for k_, v in r['elements'].items()})
    for q in r['resid_arcsec']:
        if q['tag'] != 'TESS': print('   resid', q)
    print('   TESS resid rms E %.1f N %.1f arcsec' % (np.std([q['dE'] for q in r['resid_arcsec'] if q['tag'] == 'TESS']), np.std([q['dN'] for q in r['resid_arcsec'] if q['tag'] == 'TESS'])))
    json.dump(r, open(W + f'fit_{pk}_{tag}.json', 'w'), indent=1); pickle.dump(f, open(W + f'fit_{pk}_{tag}.pkl', 'wb')); return f, r
def predict(f, exps, n=1500):
    """exps: list of (name, mjd_mid) -> place and 1-sigma ellipse from the fit covariance (CTIO)."""
    D = f.draw(n); ob = [F.ground_obs(m, 0, 0) for _, m in exps]; P = f.places(np.r_[f.x[None], D], ob); res = []
    for k, (nme, m) in enumerate(exps):
        a, d = P[0, k]; cd = np.cos(np.radians(d)); X = np.c_[(P[1:, k, 0] - a) * cd, P[1:, k, 1] - d] * 3600; C = np.cov(X.T); w = np.sqrt(np.linalg.eigvalsh(C)); res.append(dict(exposure=nme, mjd_mid=m, ra=float(a), dec=float(d), cov=C.tolist(), axes=[float(w[1]), float(w[0])]))
    return res
if __name__ == '__main__':
    G = [(58801.32385, 118.42213, 4.10555, 0.25, 'DECam z 191114'), (57451.11389, 111.91682, 6.97965, 0.25, 'DECam VR 160304 (NSC)')]
    f, r = run('p1', G, 'A'); S, P, rows = pickle.load(open(W + 'fam_p1.pkl', 'rb')); ex = sorted({(q['exposure'][:17], q['mjd_mid']) for q in rows}, key=lambda z: z[1])
    for q in predict(f, ex): print('  ', q['exposure'], round(q['mjd_mid'], 4), 'RA %.5f Dec %.5f  1-sigma axes %.2f x %.2f arcsec' % (q['ra'], q['dec'], *q['axes']))
