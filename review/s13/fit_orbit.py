"""One orbit per object through the reviewer's own positions only. Own n-body code (orbit.py, copied from review/peak3).
No starting orbit from session G or E: starts are built from two of my positions for a grid of assumed distances.
Usage: fit_orbit.py p1|p2   -> prints chi-square, residuals, leave-one-night-out; writes my_orbit_<obj>.json"""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2dist
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel
import astropy.units as u
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit
T0 = 2458650.5   # JD TDB, epoch of the state
SC = np.array([1e-4, 1e-4, 1e-4, 1e-8, 1e-8, 1e-8])

def load(obj, f=HERE + 'my_positions.json'):
    R = [r for r in json.load(open(f))['images'] if r['object'] == obj and r.get('found')]
    t = np.array([Time(r['mid_utc'], scale='utc').jd for r in R])
    return R, t, np.array([r['ra_deg'] for r in R]), np.array([r['dec_deg'] for r in R]), np.array([r['err_ra_cosdec_arcsec'] for r in R]), np.array([r['err_dec_arcsec'] for r in R])

def resid(x, t, ra, de, era, ede, weight=True):
    pr, pd, _ = orbit.predict(t, x0=x, t0=T0)
    dra = (ra - pr) * np.cos(np.radians(de)) * 3600; dde = (de - pd) * 3600
    return np.concatenate([dra / era, dde / ede]) if weight else (dra, dde)

def fit(t, ra, de, era, ede, x0):
    f = lambda p: resid(x0 + p * SC, t, ra, de, era, ede)
    r = least_squares(f, np.zeros(6), x_scale=1.0, diff_step=1e-2, method='lm', max_nfev=400)
    J = r.jac; cov = np.linalg.pinv(J.T @ J) * np.outer(SC, SC)
    return x0 + r.x * SC, cov, float((r.fun ** 2).sum())

def start(t, ra, de, rho, i, j):
    """state at T0 from two observations placed at topocentric distance rho (au), straight-line motion between them"""
    o, tdb = orbit.obs_bary(t[[i, j]])
    a, d = np.radians(ra[[i, j]]), np.radians(de[[i, j]])
    los = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]).T
    p = o + rho * los; v = (p[1] - p[0]) / (tdb[1] - tdb[0])
    return np.concatenate([p[0] + v * (T0 - tdb[0]), v])

def elements(x, t0=T0):
    """heliocentric osculating a, e, i (ecliptic J2000), r, from a barycentric ICRF state"""
    sp, sv = get_body_barycentric_posvel('sun', Time(t0, format='jd', scale='tdb'))
    r = x[:3] - sp.xyz.to_value(u.au); v = x[3:] - sv.xyz.to_value(u.au / u.d)
    eps = np.radians(23.4392911); Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r, v = Rm @ r, Rm @ v; mu = orbit.K2
    rn = np.linalg.norm(r); h = np.cross(r, v); ev = np.cross(v, h) / mu - r / rn
    a = 1 / (2 / rn - v @ v / mu)
    return dict(a_au=float(a), e=float(np.linalg.norm(ev)), i_deg=float(np.degrees(np.arccos(h[2] / np.linalg.norm(h)))), r_helio_au=float(rn), q_au=float(a * (1 - np.linalg.norm(ev))),
                node_deg=float(np.degrees(np.arctan2(h[0], -h[1])) % 360))

def best_fit(t, ra, de, era, ede, verbose=False):
    # two positions 1 to 5 months apart for the start
    dt = abs(t[:, None] - t[None, :]); ok = np.argwhere((dt > 15) & (dt < 160)); i, j = ok[np.argmin(abs(dt[ok[:, 0], ok[:, 1]] - 60))]
    if t[i] > t[j]: i, j = j, i
    best = None
    for rho in (22, 28, 34, 40, 48, 60):
        try: x, cov, c2 = fit(t, ra, de, era, ede, start(t, ra, de, rho, i, j))
        except Exception as e:
            if verbose: print('start rho', rho, 'failed', str(e)[:60]); continue
        if verbose: print('start rho %d au -> chi2 %.2f, %s' % (rho, c2, {k: round(v, 3) for k, v in elements(x).items()}), flush=True)
        if best is None or c2 < best[2]: best = (x, cov, c2)
        if c2 < 3 * (2 * len(t) - 6) + 5: break
    return best

def predict_cov(x, cov, t):
    """predicted place error (arcsec, RA*cosDec and Dec) at UTC JD t from the state covariance"""
    p0 = orbit.predict(t, x0=x, t0=T0); J = np.zeros((2, 6))
    for k in range(6):
        d = np.zeros(6); d[k] = SC[k] * 10; p = orbit.predict(t, x0=x + d, t0=T0)
        J[0, k] = (p[0][0] - p0[0][0]) * np.cos(np.radians(p0[1][0])) * 3600 / d[k]; J[1, k] = (p[1][0] - p0[1][0]) * 3600 / d[k]
    C = J @ cov @ J.T
    return p0[0][0], p0[1][0], float(np.sqrt(C[0, 0])), float(np.sqrt(C[1, 1]))

if __name__ == '__main__':
    obj = sys.argv[1]
    R, t, ra, de, era, ede = load(obj)
    x, cov, c2 = best_fit(t, ra, de, era, ede, verbose=True); dof = 2 * len(t) - 6
    dra, dde = resid(x, t, ra, de, era, ede, weight=False)
    el = elements(x); p = float(chi2dist.sf(c2, dof)) if dof > 0 else None
    print(obj, 'chi2 %.2f for %d measurements, %d degrees of freedom, probability %s' % (c2, 2 * len(t), dof, p))
    print('state:', np.array2string(x, precision=9), 'elements:', el)
    for r, a, b, ea, ed in zip(R, dra, dde, era, ede): print('%-20s %s  dRA %+.3f (%+.1f sig)  dDec %+.3f (%+.1f sig)' % (r['exposure'], r['filter'], a, a / ea, b, b / ed))
    nights = sorted(set(r['mid_utc'][:10] for r in R)); loo = []
    for n in nights:
        m = np.array([r['mid_utc'][:10] == n for r in R])
        if 2 * (~m).sum() < 6: loo.append(dict(night=n, note='too few positions left for a fit')); continue
        xl, cl, c2l = fit(t[~m], ra[~m], de[~m], era[~m], ede[~m], x)
        for k in np.where(m)[0]:
            pr, pd, sa, sd = predict_cov(xl, cl, t[k:k + 1])
            da = (ra[k] - pr) * np.cos(np.radians(de[k])) * 3600; dd = (de[k] - pd) * 3600
            ta, td = np.hypot(sa, era[k]), np.hypot(sd, ede[k])
            loo.append(dict(night=n, exposure=R[k]['exposure'], chi2_others=c2l, dof_others=int(2 * (~m).sum() - 6), miss_ra_arcsec=float(da), miss_dec_arcsec=float(dd),
                            pred_err_ra_arcsec=sa, pred_err_dec_arcsec=sd, sigma_ra=float(da / ta), sigma_dec=float(dd / td), passes=bool(abs(da / ta) < 3 and abs(dd / td) < 3)))
            print('left out %s %s: miss %+.2f %+.2f arcsec, predicted error %.2f %.2f, = %+.1f %+.1f sigma; others chi2 %.1f/%d' % (n, R[k]['exposure'], da, dd, sa, sd, da / ta, dd / td, c2l, 2 * (~m).sum() - 6), flush=True)
    json.dump(dict(object=obj, epoch_jd_tdb=T0, frame='barycentric ICRF, au and au/day', state=x.tolist(), cov=cov.tolist(), chi2=c2, dof=dof, chi2_probability=p, elements_heliocentric_ecliptic=el,
                   sigma_state=np.sqrt(np.diag(cov)).tolist(),
                   residuals_arcsec=[dict(exposure=r['exposure'], filter=r['filter'], dra_cosdec=float(a), ddec=float(b), sig_ra=float(a / ea), sig_dec=float(b / ed)) for r, a, b, ea, ed in zip(R, dra, dde, era, ede)],
                   leave_one_night_out=loo, model='Sun + 8 planets (DE440s positions), test particle, DOP853; topocentric (Blanco) astrometric place, light time iterated'),
              open(HERE + f'my_orbit_{obj}.json', 'w'), indent=1)
