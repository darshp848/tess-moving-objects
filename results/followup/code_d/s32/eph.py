"""Places of the final orbit now, and the elements file.  eph.py ORBIT OUT.json"""
import run, sys, json, pickle, numpy as np
from astropy.time import Time
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); C = f.Cloud(S, 500, -1000, 2400, h=8.); P = {}
for d in ('2020-12-02', '2024-12-01', '2026-12-25', '2027-01-20'):
    m = Time(d).mjd; ra, de, L, W = C.middle(m); P[d] = [round(ra, 5), round(de, 5), round(L * 60, 1)]
o = dict(note='heliocentric elements, median and formal 1 sigma; fit.py: TESS S32 and S5, ZTF of three seasons, three DECam places; places: geocentric RA, Dec (deg), 95% length of the region (arcsec)', elements={k: [round(float(np.median(v)), 5), round(float(np.std(v)), 5)] for k, v in S['el'].items()}, best_barycentric_icrf_au_au_per_day=S['best_bary'], epoch_jd_tdb=S['best_jd'], places=P); json.dump(o, open(sys.argv[2], 'w'), indent=1); print(json.dumps(o))
