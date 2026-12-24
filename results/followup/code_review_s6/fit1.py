"""Fit from DECam (2) + tracklet (4) only. Grid over distance and radial speed at the DECam epoch, then least squares."""
import sys, json, numpy as np; sys.path.insert(0, '/home/user/data/fu/review_s6/code')
from rorb import *
from scipy.optimize import least_squares
import warnings; warnings.filterwarnings('ignore')
OBS = json.load(open(sys.argv[1]))   # [mjd, site, ra, dec, sigma]
O = [(observer(m, s), ra, de, sg) for m, s, ra, de, sg in OBS]
T0 = O[0][0][0]; T1 = max(o[0][0] for o in O) + 1
def resid(p, ret=False):
    ob = Orbit(p, T0, T0 - 2, T1); out = []
    for (jd, pos), ra, de, sg in O:
        r, d, _ = ob.radec(jd, pos); out += [((ra - r + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / sg, (de - d) * 3600 / sg]
    return np.array(out)
# start: direction and rate from the two DECam places
def unit(ra, de): ra, de = np.radians(ra), np.radians(de); return np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
(j1, o1), ra1, de1, _ = O[0]; (j2, o2), ra2, de2, _ = O[1]; u1, u2 = unit(ra1, de1), unit(ra2, de2)
best = []
for rho in np.arange(4, 60, .5):
    vesc = np.sqrt(2 * GM[10] / rho)
    for rd in np.linspace(-.9, .9, 13) * vesc:
        x1 = o1 + rho * u1; x2 = o2 + (rho + rd * (j2 - j1)) * u2; st = np.r_[x1, (x2 - x1) / (j2 - j1)]
        hv = st[3:] - (body(10, j1 + .01) - body(10, j1 - .01)) / .02
        if hv @ hv > 2 * GM[10] / np.linalg.norm(x1 - body(10, j1)): continue
        try: c = (resid(st)**2).sum()
        except Exception: continue
        best.append((c, rho, rd, st))
best.sort(key=lambda b: b[0]); print('grid: best chi2', [(round(b[0]), b[1], round(b[2], 5)) for b in best[:8]], flush=True)
sols = []
for c, rho, rd, st in best[:8]:
    try: f = least_squares(resid, st, x_scale=np.r_[np.full(3, 1e-2), np.full(3, 1e-5)], xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=200)
    except Exception as e: print('fail', e); continue
    el = elements(f.x, T0); print('start rho', rho, 'chi2', round(float((f.fun**2).sum()), 3), {k: round(float(v), 4) for k, v in el.items()}, flush=True); sols.append((float((f.fun**2).sum()), f))
sols.sort(key=lambda s: s[0]); f = sols[0][1]; J = f.jac; cov = np.linalg.inv(J.T @ J)
print('residuals (sigma units)', f.fun.round(2)); print('residuals arcsec', (f.fun * np.repeat([o[3] for o in O], 2)).round(3))
json.dump(dict(state=f.x.tolist(), epoch=T0, cov=cov.tolist(), chi2=sols[0][0], elements=elements(f.x, T0), all=[(s[0], s[1].x.tolist()) for s in sols]), open(sys.argv[2], 'w'))
