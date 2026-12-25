"""Our data for the checks. data(KEY, POSITIONS) -> all points and the number of camera images. The TESS track (30 arcsec a point) is added for A34 while its images span under 200 days (the first orbit); later the images alone; test objects carry their own made track (geocentric)."""
import os, sys, numpy as np, core
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../code'); import ours
def data(k, J):
    j = J[k] if k in J else J[k[:3]]; g = ours.ground(j['positions']); n = len(g.t)
    if 'track' in j: q = np.array(j['track'], float); return g + core.Set(q[:, 0], core.earth(q[:, 0]), core.unit(q[:, 1], q[:, 2]), np.full((len(q), 2), 30.)), n
    return (g + ours.tess('A34') if k[:3] == 'A34' and np.ptp(g.t) < 200 else g), n
