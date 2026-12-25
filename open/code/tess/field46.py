"""What the peaks of S46 1-4 have in common: speeds, directions, places, elongation (peak list of survey-d only)."""
import json, sys, os, numpy as np
from common import *
J = json.load(open(sys.argv[1])); tr = J['tref']; F = J['peaks']['fwd']; Rv = J['peaks']['rev']; w = known.wcs_of(known.field(46, 1, 4)); O = known.tess(46)
P0 = w.all_pix2world([[1024, 1024], [100, 1024], [1950, 1024], [1024, 100], [1024, 1950]], 0); sun = (known.sun_state(tr + 2457000)[0][0] - O(tr)); sun /= np.linalg.norm(sun)
for a, d in P0:
    u = known.sky2unit(a, d); from astropy.coordinates import SkyCoord; c = SkyCoord(a, d, unit='deg').barycentrictrueecliptic; print('RA %.1f Dec %.1f ecl lon %.1f lat %.1f elongation %.1f' % (a, d, c.lon.deg, c.lat.deg, np.degrees(np.arccos(u @ sun))))
T = np.array([[h['x'], h['y'], h['vx'], h['vy'], h['z'], h['delta'], bool(h.get('known')), min(h['half']) / max(max(h['half']), 1e-3)] for h in F]); Q = np.array([[h['x'], h['y'], h['vx'], h['vy'], h['z']] for h in Rv])
sp = np.hypot(T[:, 2], T[:, 3]); pa = np.degrees(np.arctan2(T[:, 3], T[:, 2]))
for nm, k in (('fwd known', T[:, 6] > 0), ('fwd unexplained z>=7', (T[:, 6] == 0) & (T[:, 4] >= 7)), ('fwd unexplained 6.5-7', (T[:, 6] == 0) & (T[:, 4] < 7))):
    print(nm, k.sum(), 'speed', np.histogram(sp[k], [5.5, 7, 9, 11, 13, 15, 17, 19])[0], 'direction deg', np.round(np.percentile(pa[k], [5, 25, 50, 75, 95])), 'delta', np.round(np.percentile(T[k, 5], [5, 25, 50, 75, 95]), 1), 'weaker/stronger half', np.round(np.median(T[k, 7]), 2))
    print('   quadrant counts', np.histogram2d(T[k, 0], T[k, 1], bins=[[0, 512, 1024, 1536, 2048]] * 2)[0].astype(int).tolist())
print('rev speed', np.histogram(np.hypot(Q[:, 2], Q[:, 3]), [5.5, 7, 9, 11, 13, 15, 17, 19])[0], np.histogram2d(Q[:, 0], Q[:, 1], bins=[[0, 512, 1024, 1536, 2048]] * 2)[0].astype(int).tolist())
for h in F:
    if h['z'] >= 7.5 : print('%7.1f %7.1f v %6.2f %6.2f = %5.1f d %5.1f z %5.1f half %s %s' % (h['x'], h['y'], h['vx'], h['vy'], np.hypot(h['vx'], h['vy']), h['delta'], h['z'], np.round(h['half'], 1), [k['name'] for k in h.get('known', [])][:2]))
