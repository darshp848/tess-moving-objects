"""Session G: worker B's orbit of the S17 1-4 source (arc.json, window K best fit) as a barycentric ICRF state for my n-body tools.
s17_state.py ARC.json K OUT.json    B's convention (tools/b/arc.py): place, rate, ln distance, radial speed/distance at mjd (UTC) -> heliocentric state at emission time."""
import sys, json, math, numpy as np
sys.path.insert(0, '/root/work/g_s17/b'); sys.path.insert(0, '../code_F')
import arc, nb
from astropy.time import Time
d = json.load(open(sys.argv[1])); k = int(sys.argv[2]); P = arc.Path(d['start']); p = np.array([d['windows'][k]['best']]); X, V, D = P.state(p); ep = Time(P.t0, format='mjd', scale='utc').tdb.mjd - D[0] / arc.C
sp, sv = nb.bodyv(10, ep); y = np.r_[X[0] + sp, V[0] + sv]; e = nb.elements(X[0], V[0]); print('epoch MJD TDB %.5f' % ep, {a: round(float(v), 4) for a, v in e.items()}); json.dump(dict(state=y.tolist(), epoch_mjd_tdb=float(ep), source='worker B arc.json window %d' % k, elements={a: float(v) for a, v in e.items()}), open(sys.argv[3], 'w'), indent=1)
