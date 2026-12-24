import sys, gzip, json, numpy as np
sys.argv = ['x']; import third, lite
from lite import link, ephem
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from scipy.interpolate import CubicSpline
ts = [third.track('s0095_1_2','fast',1518.5,1556.9), third.track('s0106_1_2','fast',1963.4,363.98)]
q, D, P = third.cloud(ts, 1000); print({k: round(float(q[k]), 3) for k in ('chi2','prob','r','a','e','i','q')}, len(P), flush=True)
T = np.arange(2455197.5, 2461399.5, 2.0); e = get_body_barycentric('earth', Time(T, format='jd', scale='tdb')).xyz.to_value('au').T
chk = get_body_barycentric('earth', Time([D.t0], format='jd', scale='tdb')).xyz.to_value('au').T[0]; tess = ephem.tess(np.array([D.t0]))[0]; print('earth - tess at t0, au', np.abs(chk - tess).max())
U = np.array([link.model(p, D.F, D.o0, D.t0, T, e, link.PT[0], link.PP, link.MASS) for p in P]); U /= np.linalg.norm(U, axis=2)[:, :, None]; print(U.shape, flush=True)
ra = np.degrees(np.arctan2(U[..., 1], U[..., 0])) % 360; de = np.degrees(np.arcsin(U[..., 2]))
for t in (2455500, 2457000, 2458500, 2459500, 2460300, 2460700, 2460890, 2461100, 2461240):
    i = int(np.argmin(abs(T - t))); print(Time(T[i], format='jd').iso[:10], round(ra[0, i], 3), round(de[0, i], 3), 'spread deg', round(float(np.std((ra[:, i] - ra[0, i] + 180) % 360 - 180) * np.cos(np.radians(de[0, i]))), 4), round(float(np.std(de[:, i])), 4))
np.savez('cloudH.npz', T=T, U=U.astype(np.float64))
