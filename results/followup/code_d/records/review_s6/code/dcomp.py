import sys, json, numpy as np; sys.path.insert(0, '/home/user/data/fu/review_s6/code')
from rorb import *
import warnings; warnings.filterwarnings('ignore')
J = json.load(open('/home/user/tess-moving-objects/results/followup/s6_1_4_960_1072.json')); st = np.array(J['orbit']['best_barycentric_icrf']); ep = J['orbit']['epoch_jd_tdb']; D = Orbit(st, ep, 2455190., 2461500.)
F = json.load(open('/home/user/data/fu/review_s6/misc/family.json')); fam = [f for f in F['fam'] if 0.3 < f['lam'] < 0.6]; O = [Orbit(np.array(f['state']), F['epoch'], 2455190., 2461500.) for f in fam]; lam = [f['lam'] for f in fam]
print('D elements with my code at D epoch', {k: round(float(v), 4) for k, v in elements(st, ep).items()}); print('D orbit, my code, elements at my epoch', {k: round(float(v), 4) for k, v in elements(D.full(F['epoch']), F['epoch']).items()})
for m in (55500., 55900., 56300., 56650., 58494.116, 59600., 59950., 61028.47, 61399.):
    jd, ob = observer(m, 'geo'); d = D.radec(jd, ob); P = np.array([o.radec(jd, ob)[:2] for o in O]); cd = np.cos(np.radians(d[1])); E = (P[:, 0] - d[0]) * cd * 3600; N = (P[:, 1] - d[1]) * 3600
    t = np.array([E[-1] - E[0], N[-1] - N[0]]); L = np.linalg.norm(t); t /= L; a = -(E[0] * t[0] + N[0] * t[1]) / L; lm = lam[0] + a * (lam[-1] - lam[0]); perp = (E[0] + a * L * t[0]) * (-t[1]) + (N[0] + a * L * t[1]) * t[0]
    z = lambda l0: (np.interp(l0, lam, E), np.interp(l0, lam, N))
    print('MJD', m, 'D orbit lies at family value', round(lm, 4), 'cross', round(perp, 2), '" ; my 0.448 minus D (E,N arcsec)', [round(float(v), 2) for v in z(0.448)], '; 0.443 minus D', [round(float(v), 2) for v in z(0.443)])
