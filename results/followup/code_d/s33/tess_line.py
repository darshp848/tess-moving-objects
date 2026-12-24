"""x, y and speed components of the allowed orbits on one TESS CCD.  tess_line.py ORBIT sector cam ccd"""
import run, sys, pickle, numpy as np
from zs import D0
from search import orbit, known
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); s, c, k = map(int, sys.argv[2:]); fr = known.field(s, c, k); w = known.wcs_of(fr); tm = (fr['t0'] + fr['t1']) / 2; ob = known.tess(s); O = orbit.Orbits(S['bary'], S['jd'], min(S['jd'].min(), tm + 2457000) - 30, max(S['jd'].max(), tm + 2457000) + 30); P = [np.array(known.sky2pix(w, *known.unit2sky(O.seen(tm + 2457000 + d, ob(tm + d))[0]))) for d in (-1, 0, 1)]; v = (P[2] - P[0]) / 2; q = lambda z: np.percentile(z, [2.5, 50, 97.5]).round(3).tolist(); print('S', s, c, k, 'BTJD', round(tm, 3), 'x', q(P[1][0]), 'y', q(P[1][1]), 'vx', q(v[0]), 'vy', q(v[1]), 'line x(y) slope', np.polyfit(P[1][1], P[1][0], 1).round(4).tolist())
