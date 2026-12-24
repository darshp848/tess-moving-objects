"""Session G: where does a ground orbit put an object on another TESS sector's CCD? No freedom: the orbit comes from ground positions.
tess2.py FIT.json SECTOR CAM CCD TREF_BTJD   FIT.json: {"state": barycentric ICRF au, au/d, "epoch_mjd_tdb"}. Prints trimmed 0-based pixel x, y at TREF and the speed in px/day,
seen from TESS (search/known.tess: JPL Horizons vectors), with the WCS of one mid-sector frame (search/known.field, the survey's own)."""
import os, sys, json, numpy as np
os.environ.setdefault('TESS_KNOWN_CACHE', '/root/work/g_b/cache')
sys.path.insert(0, '../code_F'); sys.path.insert(0, '/home/user/tess-moving-objects')
import nb
from search import known
F = json.load(open(sys.argv[1])); sec, cam, ccd = map(int, sys.argv[2:5]); tref = float(sys.argv[5]); y = np.array(F['state']); ep = F['epoch_mjd_tdb']
t = tref + np.array([-10., -5., 0., 5., 10.]); mj = t + 56999.5; O = known.tess(sec); ob = np.array([O(x) for x in t]).reshape(-1, 3)
f = nb.integrate(y[:3], y[3:], ep, np.r_[mj, ep], rtol=1e-10); ra, de, D = nb.observe(f, mj, ob); w = known.wcs_of(known.field(sec, cam, ccd)); X, Y = known.sky2pix(w, ra, de)
print('sector %d cam %d ccd %d, BTJD %.3f: RA %.5f Dec %.5f, distance from TESS %.2f au' % (sec, cam, ccd, tref, ra[2], de[2], D[2]))
print('  x %.2f y %.2f (trimmed, 0-based) ; vx %.3f vy %.3f px/day' % (X[2], Y[2], (X[4] - X[0]) / 20, (Y[4] - Y[0]) / 20)); print('  path x', np.round(X, 1).tolist(), 'y', np.round(Y, 1).tolist())
if 'cov' in F:
    C = np.array(F['cov']); st = np.r_[np.full(3, 1e-5), np.full(3, 1e-8)]; J = []
    for k in range(6):
        y2 = y.copy(); y2[k] += st[k]; f2 = nb.integrate(y2[:3], y2[3:], ep, np.r_[mj, ep], rtol=1e-10); a2, d2, _ = nb.observe(f2, mj[2:3], ob[2:3]); x2, yy2 = known.sky2pix(w, a2, d2); J.append([(x2[0] - X[2]) / st[k], (yy2[0] - Y[2]) / st[k]])
    J = np.array(J).T; P = J @ C @ J.T; print('  1 sigma from the orbit: %.2f x %.2f px' % tuple(np.sqrt(np.linalg.eigvalsh(P))[::-1]))
