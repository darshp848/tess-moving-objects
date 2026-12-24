"""S1 only: repeat of block D of orb_a24.py with a traceback (S1 failed there)."""
import sys, json, numpy as np, traceback
sys.path.insert(0, '/home/user/tess-moving-objects'); import own_orbit as oo; oo.EP = 2458339.5
from search import known
xA = np.array(json.load(open('orb_a24.json'))['A']['state'])
for s, cam, ccd, px, py in ((1, 1, 1, 1338.5, 470.8), (69, 1, 4, 1066.2, 1675.2), (28, 1, 2, 126.7, 1046.1)):
    try:
        h = known.field(s, cam, ccd); print(s, 'header keys', list(h)[:6], 't0', h.get('t0'), 't1', h.get('t1'), 'mid ref', known.mids()[s] - 2457000)
        w = known.wcs_of(h); ob = known.tess(s); ref = known.mids()[s] - 2457000; tr = []
        for t in np.arange(np.floor(h['t0']) + 0.5, h['t1'], 1.0):
            o = np.asarray(ob(t)).ravel()[:3]; sk = oo.sky(xA, [(t + 2457000, o)])[0]; x, y = known.sky2pix(w, sk[0], sk[1]); tr.append((t, float(x[0]), float(y[0])))
        tr = np.array(tr); d = np.hypot(tr[:, 1] - px, tr[:, 2] - py); k = d.argmin(); v = (tr[-1, 1:] - tr[0, 1:]) / (tr[-1, 0] - tr[0, 0]); u = v / np.linalg.norm(v); i = np.abs(tr[:, 0] - ref).argmin(); off = np.array([px, py]) - tr[i, 1:]
        print('  S%d peak (%.1f, %.1f); orbit A at BTJD %.1f: (%.2f, %.2f); peak - orbit %+.2f %+.2f px = along track %+.2f, across %+.2f px; motion %.2f px/day; nearest approach of the path to the peak %.2f px at BTJD %.1f' % (s, px, py, tr[i, 0], tr[i, 1], tr[i, 2], off[0], off[1], off @ u, off[0] * -u[1] + off[1] * u[0], np.linalg.norm(v), d[k], tr[k, 0]))
    except Exception: traceback.print_exc()
