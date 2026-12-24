"""One orbit for the three TESS tracks of MIT Candidate-5 and the original MPC observations of 2025 VS38 (Earth's centre as observer: at most 0.25 arcsec off)."""
import sys; sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import numpy as np, requests, third
from lite import link, ephem
from astropy.time import Time
r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json=dict(desigs=['2025 VS38'], output_format=['ADES_DF']), timeout=40); print('MPC', r.status_code); O = r.json()[0]['ADES_DF']
for o in O: print(o.get('obstime'), o.get('stn'), o.get('ra'), o.get('dec'), o.get('mag'), o.get('band'))
p = [[Time(o['obstime'].rstrip('Z')).tdb.jd, float(o['ra']), float(o['dec']), .3] for o in O]; t0, t1 = min(q[0] for q in p) - 1, max(q[0] for q in p) + 1; old = ephem.tess
def obs(t): t = np.asarray(t, float); X = np.array(old(t)); g = (t > t0) & (t < t1); X[g] = ephem.earth(t[g]) if g.any() else X[g]; return X
ephem.tess = obs; link.ephem.tess = obs
T = [third.track(*a) for a in (('s0002_1_1', 'slow', 430, 932), ('s0029_1_1', 'slow', 539, 989), ('s0069_1_1', 'slow', 1719.6, 1410.6))]
G = dict(id='2025 VS38', sector=999, points=p); f = lambda q: (link.verdict(q), {k: round(float(q[k]), 4) for k in ('chi2', 'dof', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}, 'rms in sigma', np.round(q['rms_sigma'], 2).tolist())
print('ALL', f(link.fit(T + [G]))); print('ground alone', f(link.fit([G])))
