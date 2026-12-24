"""Coverage only (weights, no fluxes): how many ZTF images really hold the target place, and the summed weight there.  cover.py NAME d0 d1"""
import sys; a = sys.argv[:]; sys.argv[1] = 'run'
from zt import *
rows = [r for r in json.load(open(D0 / f'rows_{a[1]}.json')) if float(a[2]) <= r['day'] <= float(a[3])]; psi, phi, ok, why = images(rows); H = HALF; c = phi[:, H - 10:H + 11, H - 10:H + 11].mean((1, 2)); m = np.array([np.median(q[q > 0]) for q in phi]); print('listed', len(rows), 'usable', len(ok), 'covering the target', (c > .5 * m).sum(), 'depth there', round(float(25 - 2.5 * np.log10(5 / np.sqrt(c.sum()))), 2)); print([(round(rows[i]['day'], 1), rows[i]['filt'], round(float(x / y), 2)) for i, x, y in zip(ok, c, m)]); print('dropped', why)
tot = phi.sum(0); print('weight map relative to the target, steps of 43":'); print((tot[::43, ::43] / c.sum()).round(1)[::-1])
