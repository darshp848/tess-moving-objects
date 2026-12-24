"""As tess_line.py, but with the speed as the search gives it (straight-line fit over the sector) and the places at start and end.
tess_mean.py ORBIT sector cam ccd [reference BTJD]"""
import run, sys, pickle, numpy as np
from zs import D0
from search import orbit, known
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); s, c, k = map(int, sys.argv[2:5]); fr = known.field(s, c, k); w = known.wcs_of(fr); tm = float(sys.argv[5]) if len(sys.argv) > 5 else (fr['t0'] + fr['t1']) / 2; ob = known.tess(s); ch = np.random.default_rng(1).choice(len(S['bary']), 300); O = orbit.Orbits(S['bary'][ch], S['jd'][ch], min(S['jd'].min(), tm + 2457000) - 30, max(S['jd'].max(), tm + 2457000) + 30); t = np.linspace(fr['t0'], fr['t1'], 27); at = lambda x: np.array(known.sky2pix(w, *known.unit2sky(O.seen(x + 2457000, ob(x))[0]))); P = np.array([at(x) for x in t]); x = t - t.mean(); v = np.tensordot(x / (x @ x), P, (0, 0)); q = lambda z: np.percentile(z, [2.5, 50, 97.5]).round(2).tolist(); m = at(tm); print('S', s, c, k, 'reference BTJD', round(tm, 3), 'x', q(m[0]), 'y', q(m[1]), 'mean vx', q(v[0]), 'mean vy', q(v[1]), 'start', np.median(P[0], 1).round(1), 'end', np.median(P[-1], 1).round(1))
