import sys, json, numpy as np, os; sys.path.insert(0, '/home/user/data/fu/review_s6/code'); sys.dont_write_bytecode = True
from rorb import *
import warnings; warnings.filterwarnings('ignore')
F = json.load(open('/home/user/data/fu/review_s6/misc/fit_Z.json')); o = Orbit(np.array(F['state']), F['epoch'], 2455100., 2461500.); T = np.load('/home/user/data/tess.npy')
sys.path.insert(0, '/home/user/tess-moving-objects'); from search import known as LK
for sec, cam, ccd, pk in ((6, 1, 4, (959.92, 1071.87, 9.51, -1.34, 1479.1674)), (33, 1, 3, (1412.19, 168.74, 9.91, -1.31, 2214.6619))):
    fd = LK.field(sec, cam, ccd); w = LK.wcs_of(fd); ts = np.linspace(fd['t0'], fd['t1'], 9); P = []
    for t in ts:
        j = t + 2457000; ob = np.array([np.interp(j, T[:, 0], T[:, k]) for k in (1, 2, 3)]); ra, de, _ = o.radec(j, ob); x, y = LK.sky2pix(w, ra, de); P.append((float(x[0]), float(y[0])))
    P = np.array(P); cx = np.polyfit(ts - pk[4], P[:, 0], 1); cy = np.polyfit(ts - pk[4], P[:, 1], 1)
    print('S', sec, 'orbit: straight-line fit over the sector: x0 y0', round(cx[1], 2), round(cy[1], 2), 'mean speed', round(cx[0], 3), round(cy[0], 3), ' list peak:', pk[:4])
    print('   t-tref', (ts - pk[4]).round(1)); print('   orbit x', P[:, 0].round(1)); print('   peak line x', (pk[0] + pk[2] * (ts - pk[4])).round(1)); print('   orbit y', P[:, 1].round(1)); print('   peak line y', (pk[1] + pk[3] * (ts - pk[4])).round(1))
