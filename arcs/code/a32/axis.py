"""Axis ratio from second moments with a Gaussian weight, for the object, for planted copies at blank places and for the stars (rule 2). usage: axis.py image ..."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m1; sys.modules['__main__'].PSF = m1.PSF; W = m1.W; fn = W+'out/axis.json'; R = json.load(open(fn)) if os.path.exists(fn) else {}
from scipy.optimize import least_squares
def ax(f, x, y, D=None):
    g = f['psf']; rad = max(1.5*f['fwhm'], 4); xx, yy, d, v, m = m1.stamp(f, x, y, int(rad)+2); d = d if D is None else D; ok = ~m & (np.hypot(xx-x, yy-y) < rad); X, Y, Z = xx[ok]-x, yy[ok]-y, d[ok]
    def lin(p):      # the star shape stretched by exp(+-e) along a free angle
        c, s = np.cos(p[2]), np.sin(p[2]); u, w = (X-p[0])*c+(Y-p[1])*s, -(X-p[0])*s+(Y-p[1])*c; a, b = np.exp(p[3]+p[4]/2), np.exp(p[3]-p[4]/2); u, w = u/a, w/b; q = g(u*c-w*s, u*s+w*c)/a/b; A = np.c_[q, np.ones(len(q))]; k = np.linalg.lstsq(A, Z, rcond=None)[0]; return Z-A@k
    s0 = np.std(Z) or 1; best = min((least_squares(lambda p: lin(p)/s0, [0, 0, t, 0, .1], bounds=([-2, -2, -7, -.9, 0], [2, 2, 7, .9, 2.])) for t in (0, .8, 1.57, 2.36)), key=lambda r: r.cost); return float(np.exp(best.x[4]))
for k in sys.argv[1:]:
    f = pickle.load(open(W+f'out/{k}.pkl', 'rb')); o = json.load(open(W+f'out/{k}.json')); rng = np.random.default_rng(5); P = []
    for a, b in m1.blanks(f, o['x'], o['y'], 60):
        a, b = a+rng.uniform(-.5, .5), b+rng.uniform(-.5, .5); xx, yy, d, v, m = m1.stamp(f, a, b, int(max(1.5*f['fwhm'], 4))+2); P.append(ax(f, a, b, d+rng.poisson(np.clip(o['flux']*f['psf'](xx-a, yy-b)*f['gain'], 0, None))/f['gain']))
    R[k] = dict(ratio=round(ax(f, o['x'], o['y']), 2), planted_median=round(float(np.median(P)), 2), planted_975=round(float(np.percentile(P, 97.5)), 2)); print(k, R[k], flush=True)
json.dump(R, open(fn, 'w'), indent=1)
