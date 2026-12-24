"""Fit one orbit (6 state components at JD 2458941.25 TDB) to the reviewer's own 11 positions. Own n-body code (orbit.py).
Usage: fit_orbit.py [positions.json]  -> prints chi-square and residuals, writes my_orbit.json"""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit

def load(f):
    R = json.load(open(f))['images']
    t = np.array([Time(r['mid_utc'], scale='utc').jd for r in R])
    return R, t, np.array([r['ra_deg'] for r in R]), np.array([r['dec_deg'] for r in R]), np.array([r['err_ra_cosdec_arcsec'] for r in R]), np.array([r['err_dec_arcsec'] for r in R])

def resid(x, t, ra, de, era, ede, weight=True):
    pr, pd, _ = orbit.predict(t, x0=x, t0=orbit.T0)
    dra = (ra - pr) * np.cos(np.radians(de)) * 3600; dde = (de - pd) * 3600
    return np.concatenate([dra / era, dde / ede]) if weight else (dra, dde)

def fit(t, ra, de, era, ede, x0=orbit.X0):
    sc = np.array([1e-4, 1e-4, 1e-4, 1e-8, 1e-8, 1e-8])
    f = lambda p: resid(x0 + p * sc, t, ra, de, era, ede)
    r = least_squares(f, np.zeros(6), x_scale=1.0, diff_step=1e-2, method='lm')
    J = r.jac; cov = np.linalg.inv(J.T @ J) * np.outer(sc, sc)
    return x0 + r.x * sc, cov, float((r.fun ** 2).sum())

if __name__ == '__main__':
    R, t, ra, de, era, ede = load(sys.argv[1] if len(sys.argv) > 1 else HERE + 'my_positions.json')
    x, cov, chi2 = fit(t, ra, de, era, ede)
    dra, dde = resid(x, t, ra, de, era, ede, weight=False)
    d0a, d0d = resid(orbit.X0, t, ra, de, era, ede, weight=False)
    print('chi2 %.2f for %d measurements, 6 parameters, %d degrees of freedom' % (chi2, 2 * len(t), 2 * len(t) - 6))
    print('chi2 of the same positions against the lead orbit as given (no fit): %.2f' % ((d0a / era) ** 2 + (d0d / ede) ** 2).sum())
    print('state (au, au/d) at JD %.2f TDB:' % orbit.T0, np.array2string(x, precision=9)); print('minus lead state:', np.array2string(x - orbit.X0, precision=9))
    print('1-sigma:', np.array2string(np.sqrt(np.diag(cov)), precision=9))
    for r, a, b, ea, ed in zip(R, dra, dde, era, ede): print('%-20s %s  dRA %+.3f (%+.1f sig)  dDec %+.3f (%+.1f sig)' % (r['exposure'][:20], r['filter'], a, a / ea, b, b / ed))
    print('rms residual: RA %.3f Dec %.3f arcsec' % (np.sqrt((dra ** 2).mean()), np.sqrt((dde ** 2).mean())))
    json.dump(dict(epoch_jd_tdb=orbit.T0, frame='barycentric ICRF, au and au/day', state=x.tolist(), cov=cov.tolist(), chi2=chi2, dof=2 * len(t) - 6,
                   residuals_arcsec=[dict(exposure=r['exposure'], filter=r['filter'], dra_cosdec=float(a), ddec=float(b), sig_ra=float(a / ea), sig_dec=float(b / ed)) for r, a, b, ea, ed in zip(R, dra, dde, era, ede)],
                   model='Sun + 8 planets (DE440s positions), test particle, DOP853; topocentric (Blanco) astrometric place, light time iterated'), open(HERE + 'my_orbit.json', 'w'), indent=1)
