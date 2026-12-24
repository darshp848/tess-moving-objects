"""Reviewer 2: TESS pixel track of an orbit with my own integrator and light-time; search/known is used only for the spacecraft position and the sky-to-pixel map.
Usage: rev2_tess.py rev2_orbit.json SECTOR CAM CCD TREF_BTJD"""
import os, sys, json, numpy as np
os.environ.setdefault('TESS_KNOWN_CACHE', '/root/work/g_b/cache'); sys.path.insert(0, '/home/user/tess-moving-objects'); sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_G')
import rev2_orbit as O
from search import known
J = json.load(open(sys.argv[1])); sec, cam, ccd = map(int, sys.argv[2:5]); tref = float(sys.argv[5]); t0 = 59073.89820168214
t = tref + np.array([-10., -5., 0., 5., 10.]); mj = t + 56999.5; T = known.tess(sec); ob = np.array([T(x) for x in t]).reshape(-1, 3); w = known.wcs_of(known.field(sec, cam, ccd))
print('TESS barycentric distance (au, sanity):', np.round(np.linalg.norm(ob, axis=1), 4).tolist())
for lab in ('all',) + tuple(k for k in J if k.startswith('fit ') and 'state' in J[k]):
    s = np.array(J[lab]['state']); p = O.predict(s, t0, list(zip(mj, ob))); X, Y = known.sky2pix(w, p[:, 0], p[:, 1])
    print(lab, ': RA %.5f Dec %.5f  x %.2f y %.2f  vx %.3f vy %.3f px/day ; from the blind peak (1479.73, 1957.50): %.2f px' % (p[2, 0], p[2, 1], X[2], Y[2], (X[4] - X[0]) / 20, (Y[4] - Y[0]) / 20, np.hypot(X[2] - 1479.73, Y[2] - 1957.50)))
