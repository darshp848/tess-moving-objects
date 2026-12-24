import sys, json, numpy as np; sys.path.insert(0, '/home/user/data/fu/review_s6/code')
from rorb import *; from scipy.optimize import least_squares
import warnings; warnings.filterwarnings('ignore')
OBS = json.load(open('/home/user/data/fu/review_s6/misc/obs_R.json')); F = json.load(open('/home/user/data/fu/review_s6/misc/fit_R.json'))
O = [(observer(m, s), ra, de, sg) for m, s, ra, de, sg in OBS]; T0 = O[0][0][0]; T1 = max(o[0][0] for o in O) + 1; o1 = O[0][0][1]
st0 = np.array(F['state']); cov = np.array(F['cov']); u = (st0[:3] - o1); rho0 = np.linalg.norm(u); u /= rho0; g = np.r_[u, 0, 0, 0]; srho = np.sqrt(g @ cov @ g); print('rho0', rho0, 'sigma rho', srho, flush=True)
def resid(p, rk):
    ob = Orbit(p, T0, T0 - 2, T1); out = []
    for (jd, pos), ra, de, sg in O:
        r, d, _ = ob.radec(jd, pos); out += [((ra - r + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / sg, (de - d) * 3600 / sg]
    return np.r_[out, (np.linalg.norm(p[:3] - o1) - rk) / 1e-8]
fam = []; dirn = cov @ g / (g @ cov @ g)
for lam in np.linspace(-3, 3, 49):
    rk = rho0 + lam * srho; p0 = st0 + dirn * lam * srho
    f = least_squares(resid, p0, args=(rk,), x_scale=np.r_[np.full(3, 1e-2), np.full(3, 1e-5)], xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=60)
    c = float((f.fun[:-1]**2).sum()); el = elements(f.x, T0); fam.append(dict(lam=float(lam), state=f.x.tolist(), chi2=c, a=el['a'], e=el['e'], i=el['i'])); print(round(lam, 3), 'chi2', round(c, 2), 'a', round(el['a'], 4), flush=True)
json.dump(dict(epoch=T0, fam=fam), open('/home/user/data/fu/review_s6/misc/family.json', 'w'))
