"""Worker N: place of the three-sector object in S89 2-1, from S9 + S35 + S62.  usage: cd /home/user/revp; python /path/tools/n/place89.py"""
import sys; sys.path[:0] = ['/home/user/tess-moving-objects/tools/n']
from orbit3 import *; import ahead
s, c, k = 89, 2, 1; ahead.headers([s], (c,), (1, 2, 3, 4)); ahead.headers([s]); H = ahead.H[s, 1, 1]; a, b = H['t0'] + 2457000, H['t1'] + 2457000; m = (a + b) / 2; ts = np.array([a + .3, m, b - .3])
for nm, t in (('S9 + S35', tr[:2]), ('S9 + S35 + S62', tr)):
    q, D, P = third.cloud(t); ra, de, d = sky(D, P, ts, ephem.tess(ts)); z = ahead.cen(s, c, k); XY = [np.array(known.sky2pix(z[0], ra[:, i], de[:, i])) for i in range(3)]; v = (XY[2] - XY[0]) / (ts[2] - ts[0])
    print(nm, 'BTJD %.2f to %.2f, middle %.3f' % (a - 2457000, b - 2457000, m - 2457000), 'x', pc(XY[1][0], 1), 'y', pc(XY[1][1], 1), 'vx', pc(v[0], 2), 'vy', pc(v[1], 2), 'RA', pc(ra[:, 1], 4), 'Dec', pc(de[:, 1], 4), 'x ends', np.round([np.median(XY[0][0]), np.median(XY[2][0])]), 'y ends', np.round([np.median(XY[0][1]), np.median(XY[2][1])]))
