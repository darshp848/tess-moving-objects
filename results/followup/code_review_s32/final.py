"""Reviewer's orbit from all it has: 4 DECam places measured by the reviewer (2 on 1 November 2018) + the two TESS peaks (8" each).
Also a DECam-4 fit (8 numbers). Writes state, covariance, and a geocentric ephemeris with 1-sigma spread."""
import json, sys, numpy as np
from scipy.optimize import least_squares
from orb import *
import tesschk as tc
D = '/home/user/data/fu/review_s32/'
m2, r2, d2 = json.load(open(D + 'second.json'))
DEC = [(58423.25559116 + 125 / 86400, 74.091768, -3.547199, .12), (m2, r2, d2, .25), (58741.3677527 + 106 / 86400, 77.205641, -0.394378, .2), (58765.37389923 + 25 / 86400, 77.029150, -0.696345, .12)]
G = [site_obs(o[0]) for o in DEC]; OBS = list(DEC)
def add_tess():
    M = json.load(open(tc.T + 's0005_1_2.json'))
    for s, k, tref, (x, y) in (('s0005', 's5', M['tref'], (758.9, 696.6)), ('s0032', 's32', 2187.239641694077, (814.668, 1533.161))):
        w, h = tc.wcs(s); ra, de = w.all_pix2world(x, y, 0); jd = 2457000 + tref; G.append((jd, tc.tess(k)(jd))); OBS.append((None, float(ra), float(de), 8.)); print(s, 'peak sky place from the FFI header: RA %.4f Dec %.4f' % (ra, de))
def res(s, jd0, full=False):
    O = Orbit(s, jd0, span=(2458420., 2459190.)); out = []
    for (jd, ob), o in zip(G, OBS):
        ra, de, _ = O.radec(jd, ob); out += [(ra - o[1]) * 3600 * np.cos(np.radians(o[2])) / (1 if full else o[3]), (de - o[2]) * 3600 / (1 if full else o[3])]
    return np.array(out)
if __name__ == '__main__':
    F = json.load(open(D + 'fit3.json'))[0]; jd0 = F['jd0']
    for name in ('decam4', 'all'):
        if name == 'all': add_tess()
        r = least_squares(res, F['state'], args=(jd0,), x_scale=[1, 1, 1, 1e-3, 1e-3, 1e-3], xtol=1e-13, ftol=1e-13, gtol=1e-13)
        C = np.linalg.inv(r.jac.T @ r.jac); el = elements(r.x, jd0); rr = res(r.x, jd0, True).reshape(-1, 2)
        rng = np.random.default_rng(2); E = np.array([list(elements(s, jd0).values()) for s in rng.multivariate_normal(r.x, C, 300)])
        print(name, 'chi2 %.2f for %d numbers - 6' % ((r.fun ** 2).sum(), len(r.fun))); print('  residuals E,N arcsec:', ' '.join('(%+.2f %+.2f)' % tuple(v) for v in rr))
        print('  ' + ', '.join('%s %.4f +- %.4f' % (k, v, s) for (k, v), s in zip(el.items(), E.std(0))))
        json.dump(dict(state=r.x.tolist(), jd0=jd0, cov=C.tolist(), el=el), open(D + f'orbit_{name}.json', 'w'))
