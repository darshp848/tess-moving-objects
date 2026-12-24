import sys, json, numpy as np; sys.path.insert(0, '/home/user/data/fu/review_s6/code')
from rorb import *
F = json.load(open('/home/user/data/fu/review_s6/misc/family.json')); ep = F['epoch']; mj = np.arange(55197., 61410., 1.)
jd = Time(mj, format='mjd', scale='utc').tdb.jd; E = np.array([earth(j) for j in jd]); out = []
for f in F['fam']:
    o = Orbit(np.array(f['state']), ep, jd[0] - 2, jd[-1] + 2); out.append([o.radec(j, e)[:2] for j, e in zip(jd, E)])
np.savez('/home/user/data/fu/review_s6/misc/table.npz', mjd=mj, radec=np.array(out), lam=[f['lam'] for f in F['fam']])
