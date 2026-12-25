"""Place of each old night from the orbit of all other nights of the file (splits.py, class Obj). predict.py FILE.psv OUT.json ; SPLITS = folder of splits.py, SPLITS_CACHE = folder of de440s.bsp"""
import os, sys, json, numpy as np; sys.path.insert(0, os.environ['SPLITS']); import splits as S, run_splits as R
from scipy.stats import chi2 as X2
P = R.read(sys.argv[1]); out = {}
def pred(tr, te, jd_extra=None):
    s = R.make(tr); S.analyse(s); p, c, cov = s.best; t = R.make(te, s.t0); t.F, t.o0, t.k0 = s.F, s.o0, s.k0; m = t.miss(p); J = np.zeros((2 * t.n, 6))
    for k, h in enumerate(s.STEP): e = np.zeros(6); e[k] = h; J[:, k] = ((t.miss(p + e) - t.miss(p - e)) / 2 / h).ravel()
    C = J @ cov @ J.T; pl = []
    for i in range(t.n):
        u = S.model(p, s.F, s.o0, s.k0, t.jd[i:i + 1], t.obs[i:i + 1], S.PT, S.PP, S.MASS)[0]; c2 = C[2 * i:2 * i + 2, 2 * i:2 * i + 2]; M = c2 + np.diag(t.sg[i]**2); d = m[i]; ch = float(d @ np.linalg.solve(M, d)); T = 9 * M; area = float(np.pi * np.sqrt(np.linalg.det(T)))
        pl.append(dict(id=te_sorted(te)[i]['obsSubID'], utc=t.utc[i], ra=float(np.degrees(np.arctan2(u[1], u[0])) % 360), dec=float(np.degrees(np.arcsin(u[2]))), miss_EN=[float(v) for v in d], cov_pred=c2.tolist(), pred_sigma=np.sqrt(np.linalg.eigvalsh(c2)).tolist(), meas_sigma=t.sg[i].tolist(), cov_total=M.tolist(), area_3sigma_arcsec2=area, chi2=ch, chance=float(X2.sf(ch, 2))))
    return dict(n_train=s.n, chi2=float(c), dof=2 * s.n - 6, a=R.full(s, p, s.t0)['a'], places=pl)
te_sorted = lambda te: sorted(te, key=lambda q: q['obsTime'])
for nt in ('2000-09-03', '2001-09-11', '2001-09-19'):
    te = [q for q in P if q['obsTime'][:10] == nt]; tr = [q for q in P if q['obsTime'][:10] != nt]; out[nt] = pred(tr, te); [print(nt, q['id'], '%.6f %.6f' % (q['ra'], q['dec']), 'miss', np.round(q['miss_EN'], 3), 'pred sig', np.round(q['pred_sigma'], 3), 'area', round(q['area_3sigma_arcsec2'], 3), 'chi2', round(q['chi2'], 2), 'p', round(q['chance'], 3)) for q in out[nt]['places']]
te = [q for q in P if q['obsTime'][:4] < '2010']; out['all_old_left_out'] = pred([q for q in P if q not in te], te); [print('2016-2024 only', q['id'], np.round(q['miss_EN'], 2), np.round(q['pred_sigma'], 2), 'area', round(q['area_3sigma_arcsec2'], 1), round(q['chance'], 3)) for q in out['all_old_left_out']['places']]
# left-out CFHT B frame and CFHT R/B motion from the whole file
s = R.make(P); S.analyse(s); p = s.best[0]; b = dict(P[0]); t2 = [dict(obsTime=u, stn=st, ra=0., dec=0., rmsRA=.02, rmsDec=.02) for u, st in (('2001-09-11T09:33:26.050', 'T14'), ('2001-09-11T09:36:44.610', 'T14'), ('2000-09-03T05:49:39.296', '645'), ('2000-09-03T06:49:39.296', '645'), ('2001-09-19T06:01:31.964', '645'), ('2001-09-19T07:01:31.964', '645'))]; q = R.make(t2, s.t0); u = S.model(p, s.F, s.o0, s.k0, q.jd, q.obs, S.PT, S.PP, S.MASS); ra, de = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2]))
out['full_fit'] = {k: [float(a), float(d)] for k, a, d in zip(q.utc, ra, de)}; order = dict(zip(q.utc, range(6)))
for i, j, n in (('2001-09-11T09:33:26.050', '2001-09-11T09:36:44.610', 'motion_R_to_B_EN_arcsec'), ('2000-09-03T05:49:39.296', '2000-09-03T06:49:39.296', 'motion_2000_arcsec_per_h_EN'), ('2001-09-19T06:01:31.964', '2001-09-19T07:01:31.964', 'motion_2001_arcsec_per_h_EN')): i, j = order[i], order[j]; out[n] = [float((ra[j] - ra[i]) * np.cos(np.radians(de[i])) * 3600), float((de[j] - de[i]) * 3600)]; print(n, out[n])
json.dump(out, open(sys.argv[2], 'w'), indent=1)
