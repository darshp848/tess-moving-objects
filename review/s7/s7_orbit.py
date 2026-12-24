"""One orbit through my own S7 1-4 positions (own n-body code orbit.py), leave-one-out predictions with their
errors, and the place at the 2018-09-02 06:00 exposure. Start values: a grid over distance and radial speed."""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit, fit_orbit
R, t, ra, de, era, ede = fit_orbit.load(HERE + 'my_positions.json')
orbit.T0 = float(np.round(Time(t[1], format='jd', scale='utc').tdb.jd, 2))   # epoch: near the second image

def unit(a, d): a, d = np.radians(a), np.radians(d); return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
def start(rho, rhodot):
    """rough state at T0 from images 1 and 3 (43 days apart), for assumed distance (au) and radial speed (au/day)"""
    o, tdb = orbit.obs_bary(t[[0, 6]])
    p1 = o[0] + (rho + rhodot * (tdb[0] - orbit.T0)) * unit(ra[0], de[0]); p3 = o[1] + (rho + rhodot * (tdb[1] - orbit.T0)) * unit(ra[6], de[6])
    v = (p3 - p1) / (tdb[1] - tdb[0]); return np.concatenate([p1 + v * (orbit.T0 - tdb[0]), v])

def fit(sel, x0):
    sc = np.array([1e-3, 1e-3, 1e-3, 1e-7, 1e-7, 1e-7])
    f = lambda p: fit_orbit.resid(x0 + p * sc, t[sel], ra[sel], de[sel], era[sel], ede[sel])
    r = least_squares(f, np.zeros(6), diff_step=1e-3, method='lm', max_nfev=400)
    # Gauss-Newton steps with a central-difference Jacobian. Needed: with 4 images the valley is flat and MINPACK alone
    # stopped early (found by comparing with the lead's own_nbody.py, which reached a lower chi-square for "2024 left out").
    p = r.x.copy(); h = 0.02
    def jac(p):
        J = np.zeros((len(f(p)), 6))
        for i in range(6):
            dp = np.zeros(6); dp[i] = h; J[:, i] = (f(p + dp) - f(p - dp)) / (2 * h)
        return J
    for _ in range(25):
        res = f(p); J = jac(p); step = np.linalg.lstsq(J, -res, rcond=1e-14)[0]; lam = 1.0
        while lam > 1e-3 and (f(p + lam * step) ** 2).sum() > (res ** 2).sum(): lam /= 2
        if lam <= 1e-3: break
        p = p + lam * step
        if np.max(abs(lam * step)) < 1e-4: break
    r.x = p; r.fun = f(p); J = jac(p)
    U, s_, Vt = np.linalg.svd(J, full_matrices=False); cov = (Vt.T * (1 / s_ ** 2)) @ Vt * np.outer(sc, sc)
    return x0 + r.x * sc, cov, float((r.fun ** 2).sum())

def sky_cov(x, cov, tj):
    a, d, _ = orbit.predict(tj, x0=x, t0=orbit.T0); c = np.cos(np.radians(d[0])); J = np.zeros((2, 6)); sc = np.array([1e-4] * 3 + [1e-8] * 3)
    for i in range(6):
        dx = np.zeros(6); dx[i] = sc[i]; a2, d2, _ = orbit.predict(tj, x0=x + dx, t0=orbit.T0); a1, d1, _ = orbit.predict(tj, x0=x - dx, t0=orbit.T0)
        J[0, i] = (a2[0] - a1[0]) * c * 3600 / (2 * sc[i]); J[1, i] = (d2[0] - d1[0]) * 3600 / (2 * sc[i])
    return a[0], d[0], J @ cov @ J.T

def elements(x):
    """heliocentric-free, barycentric osculating elements (ecliptic J2000), total solar-system mass"""
    mu = orbit.K2 * sum(orbit.BOD.values()); eps = np.radians(23.4392911); Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r = Rm @ x[:3]; v = Rm @ x[3:]; rn = np.linalg.norm(r); h = np.cross(r, v); e = np.cross(v, h) / mu - r / rn; en = np.linalg.norm(e)
    a = 1 / (2 / rn - v @ v / mu); inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); node = np.degrees(np.arctan2(h[0], -h[1])) % 360
    return dict(a=float(a), e=float(en), i=float(inc), q=float(a * (1 - en)), node=float(node), r=float(rn))

if __name__ == '__main__':
    allsel = np.arange(len(t)); best = None; tried = []
    for rho in (25, 32, 38, 43, 48, 55, 70):
        for rd in (-0.001, 0.0, 0.001):
            try: x, cov, chi2 = fit(allsel, start(rho, rd))
            except Exception as e: continue
            tried.append((rho, rd, chi2, float(np.linalg.norm(x[:3]))))
            if best is None or chi2 < best[2]: best = (x, cov, chi2)
    for q in tried: print('start rho %g rhodot %g -> chi2 %.2f, r %.3f au' % q)
    x, cov, chi2 = best
    x, cov, chi2 = fit(allsel, x)
    dra, dde = fit_orbit.resid(x, t, ra, de, era, ede, weight=False)
    print('\nchi2 %.2f for %d numbers, 6 parameters, %d degrees of freedom' % (chi2, 2 * len(t), 2 * len(t) - 6))
    print('state (barycentric ICRF, au, au/day) at JD %.2f TDB:' % orbit.T0, np.array2string(x, precision=9)); print('1-sigma:', np.array2string(np.sqrt(np.diag(cov)), precision=9))
    el = elements(x); print('barycentric elements:', {k: round(v, 4) for k, v in el.items()})
    res = []
    for r_, a, b, ea, ed in zip(R, dra, dde, era, ede):
        print('%-18s %s  dRA %+.3f (%+.2f sig)  dDec %+.3f (%+.2f sig)' % (r_['exposure'][:18], r_['filter'], a, a / ea, b, b / ed)); res.append(dict(exposure=r_['exposure'], dra=float(a), ddec=float(b), sig_ra=float(a / ea), sig_dec=float(b / ed)))
    # leave one NIGHT out
    print('\nleave one night out, predict its images from the other nights (measured minus predicted):'); loo = []
    nights = sorted(set(r_['header_date_obs'][:10] for r_ in R)); nidx = np.array([nights.index(r_['header_date_obs'][:10]) for r_ in R])
    for n, night in enumerate(nights):
        sel = allsel[nidx != n]; xk, ck, chik = fit(sel, x)
        for k in allsel[nidx == n]:
            pa, pd, P = sky_cov(xk, ck, t[k]); c = np.cos(np.radians(de[k]))
            d = np.array([(ra[k] - pa) * c * 3600, (de[k] - pd) * 3600]); sp = np.sqrt(np.diag(P)); comb = np.hypot(sp, [era[k], ede[k]])
            Cc = P + np.diag([era[k] ** 2, ede[k] ** 2]); c2 = float(d @ np.linalg.solve(Cc, d))
            print('%s %-18s %s dRA %+.3f dDec %+.3f arcsec; predicted 1-sigma %.3f %.3f; combined %.3f %.3f; in sigma %+.2f %+.2f; chi2(2) %.2f; fit of the others: chi2 %.2f (%d dof)' % (night, R[k]['exposure'][:18], R[k]['filter'], d[0], d[1], sp[0], sp[1], comb[0], comb[1], d[0] / comb[0], d[1] / comb[1], c2, chik, 2 * len(sel) - 6))
            loo.append(dict(night=night, exposure=R[k]['exposure'], meas_minus_pred=d.tolist(), pred_sigma=sp.tolist(), combined_sigma=comb.tolist(), nsig=(d / comb).tolist(), chi2_2d=c2, chi2_fit_of_others=chik))
    # the three claimed 2016 VR images (not reachable in pixels): where my orbit puts the object
    from astropy.time import Time as _T
    pred16 = []
    for mjd in (57450.117, 57450.119, 57089.120):
        pa, pd, P = sky_cov(x, cov, mjd + 2400000.5); pred16.append(dict(mjd=mjd, ra=pa, dec=pd, sigma=np.sqrt(np.diag(P)).tolist()))
        print('prediction at MJD %.3f: %.6f %+.6f, 1-sigma %.2f %.2f arcsec' % (mjd, pa, pd, *np.sqrt(np.diag(P))))
    from scipy.stats import chi2 as _c2
    json.dump(dict(epoch_jd_tdb=orbit.T0, state=x.tolist(), cov=cov.tolist(), chi2=chi2, dof=2 * len(t) - 6, p=float(_c2.sf(chi2, 2 * len(t) - 6)), elements_barycentric_ecliptic=el, residuals=res, leave_one_night_out=loo, predictions_2016_2015=pred16,
                   model='Sun + 8 planets (DE440s), DOP853, topocentric Blanco, light time iterated'), open(HERE + 'my_orbit.json', 'w'), indent=1)
