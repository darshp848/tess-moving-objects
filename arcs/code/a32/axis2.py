"""Axis ratio in a second way: a plain elliptical Gaussian (free center, two widths, angle, flux, sky), the method of mpc/code/A32_measure.py; not compared with the star shape. Object, 300 planted copies, stars. usage: axis2.py image ..."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m1; sys.modules['__main__'].PSF = m1.PSF; W = m1.W; R = {}
from scipy.optimize import least_squares

def eg(f, x, y, D=None):
    rad = max(1.5*f['fwhm'], 4); xx, yy, d, v, m = m1.stamp(f, x, y, int(rad)+2); d = d if D is None else D; ok = ~m & (np.hypot(xx-x, yy-y) < rad); X, Y, Z = xx[ok]-x, yy[ok]-y, d[ok]; s0 = np.std(Z) or 1; s = f['fwhm']/2.355
    def lin(p): c, k = np.cos(p[2]), np.sin(p[2]); u, w = (X-p[0])*c+(Y-p[1])*k, -(X-p[0])*k+(Y-p[1])*c; g = np.exp(-.5*((u/p[3])**2+(w/p[4])**2)); A = np.c_[g, np.ones(len(g))]; q = np.linalg.lstsq(A, Z, rcond=None)[0]; return (Z-A@q)/s0
    b = min((least_squares(lin, [0, 0, t, s*1.1, s*.9], bounds=([-3, -3, -7, .3*s, .3*s], [3, 3, 7, 3.5*s, 3.5*s])) for t in (0, .8)), key=lambda r: r.cost); return float(max(b.x[3:])/min(b.x[3:]))
import axis_fn as A1
for k in sys.argv[1:]:
    f = pickle.load(open(W+f'out/{k}.pkl', 'rb')); o = json.load(open(W+f'out/{k}.json')); rng = np.random.default_rng(11); P, Q = [], []
    for a, b in m1.blanks(f, o['x'], o['y'], 300, rmax=900):
        a, b = a+rng.uniform(-.5, .5), b+rng.uniform(-.5, .5); xx, yy, d, v, m = m1.stamp(f, a, b, int(max(1.5*f['fwhm'], 4))+2); e = d+rng.poisson(np.clip(o['flux']*f['psf'](xx-a, yy-b)*f['gain'], 0, None))/f['gain']; P.append(eg(f, a, b, e))
        if len(Q) < 200: Q.append(A1.ax(f, a, b, e))
    g, h = eg(f, o['x'], o['y']), A1.ax(f, o['x'], o['y']); st = f['st'][np.argsort(-f['st'][:, 5])][:25]
    R[k] = dict(gauss=round(g, 2), planted_as_long_gauss=round(float(np.mean(np.array(P) >= g)), 3), planted_gauss_50_95=[round(float(z), 2) for z in np.percentile(P, [50, 95])], stretched_star=round(h, 2), planted_as_long_stretched=round(float(np.mean(np.array(Q) >= h)), 3), stars_gauss=round(float(np.median([eg(f, s[0], s[1]) for s in st])), 2)); print(k, R[k], flush=True)
json.dump(R, open(W+'out/axis2.json', 'w'), indent=1)
