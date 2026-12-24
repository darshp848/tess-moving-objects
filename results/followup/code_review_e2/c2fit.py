"""Claim 2: my own orbit from season-stack centroids (ZTF) and the TESS track; places relative to the record's path."""
import json, glob, sys, numpy as np, orb
s = json.load(open('/root/work/rev2/s18_state_record.json')); T = orb.Traj(np.array(s['X']), s['jd0'], 2458300., 2461000.); PAL = (-116.8597, 33.3581, 1700.); H = 60
tags = sys.argv[1].split(','); rows = []
for t in tags:
    sn = np.load(f'/root/work/rev2/s18_sn_{t}.npy'); R = json.load(open(f'/root/work/rev2/s18_res_{t}.json')); per = np.array([(p[0], p[3]) for p in R['per']]); w = 1 / per[:, 1]**2; mjd = float((per[:, 0] * w).sum() / w.sum())
    b = sn[H - 5:H + 6, H - 5:H + 6]; k = np.unravel_index(np.argmax(b), b.shape); py, px = k[0] + H - 5, k[1] + H - 5; c = sn[py - 1:py + 2, px - 1:px + 2]
    dx = 0.5 * (c[1, 0] - c[1, 2]) / (c[1, 0] - 2 * c[1, 1] + c[1, 2]); dy = 0.5 * (c[0, 1] - c[2, 1]) / (c[0, 1] - 2 * c[1, 1] + c[2, 1]); E_ = px - H + float(np.clip(dx, -.5, .5)); N_ = py - H + float(np.clip(dy, -.5, .5)); pk = float(sn[py, px]); sg = max(0.25, 1.0 / pk * 2.2)   # centroid error about FWHM / S/N, floor 0.25
    p, jd = orb.site_obs(mjd, *PAL); ra, de, _ = T.sky(jd, p); ra = ra[0, 0] + E_ / 3600 / np.cos(np.radians(de[0, 0])); de = de[0, 0] + N_ / 3600; rows.append((jd[0], p[0], float(ra), float(de), sg)); print(t, 'mean MJD %.1f, n %d, peak S/N %.1f, offset from the record path E %.2f N %.2f arcsec, error used %.2f' % (mjd, len(per), pk, E_, N_, sg), flush=True)
tr = [h for h in json.load(open('/home/user/tess-moving-objects/results/part-c/s0006_1_2_slow_known.json'))['fwd'] if abs(h['x'] - 548.0) < 2][0]['track']; o = rows + orb.tess_obs(tr, 10.); f = orb.Fit(o, s['jd0']); X, c2 = f.solve(np.array(s['X'])); e = orb.elements(X, s['jd0']); e0 = orb.elements(np.array(s['X']), s['jd0'])
XX = np.random.default_rng(2).multivariate_normal(X, f.cov, 300); E = [orb.elements(x, s['jd0']) for x in XX]
print('chi2 %.2f for %d numbers' % (c2, 2 * len(o))); print('mine  :', '; '.join('%s %.4f +- %.4f' % (k, e[k], np.std([q[k] for q in E])) for k in ('a', 'e', 'q', 'i', 'node', 'peri', 'r'))); print('record:', '; '.join('%s %.4f' % (k, e0[k]) for k in ('a', 'e', 'q', 'i', 'node', 'peri', 'r')))
R, dx, dy = f.res(np.atleast_2d(X)); print('resid E', dx[0].round(2), '\nresid N', dy[0].round(2))
T2 = orb.Traj(np.vstack([X, XX[:200]]), s['jd0'], 2458300., 2461500.)
for m in (60300., 60670., 61399.):
    p, jd = orb.geo(m); ra, de, _ = T2.sky(jd, p); r0, d0, _ = T.sky(jd, p); cd = np.cos(np.radians(de[0, 0])); print('MJD %.0f geocentre: mine RA %.5f Dec %.5f; mine minus record E %.1f N %.1f arcsec; 1 sigma E %.1f N %.1f' % (m, ra[0, 0], de[0, 0], (ra[0, 0] - r0[0, 0]) * cd * 3600, (de[0, 0] - d0[0, 0]) * 3600, np.std(ra[0, 1:]) * cd * 3600, np.std(de[0, 1:]) * 3600))
json.dump(dict(X=X.tolist(), jd0=s['jd0'], cov=f.cov.tolist(), el=e), open('/root/work/rev2/c2_myorbit.json', 'w'))
