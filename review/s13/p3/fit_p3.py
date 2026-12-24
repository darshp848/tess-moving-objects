"""p3: one orbit through my own positions only, each night left out. Uses the functions of ../fit_orbit.py. Usage: fit_p3.py [--skip NIGHT]"""
import sys, os, json, numpy as np
from scipy.stats import chi2 as chi2dist
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '..')
import fit_orbit as fo
R, t, ra, de, era, ede = fo.load('p3', HERE + 'my_positions.json')
tag = ''
if '--skip' in sys.argv:
    n = sys.argv[sys.argv.index('--skip') + 1]; k = np.array([r['mid_utc'][:10] != n for r in R]); tag = '_without_' + n
    R = [r for r, kk in zip(R, k) if kk]; t, ra, de, era, ede = t[k], ra[k], de[k], era[k], ede[k]
best = None
for i, j in ((0, 2), (0, 1), (1, 2)):
    for rho in (18, 22, 26, 30, 36, 44):
        try: x, cov, c2 = fo.fit(t, ra, de, era, ede, fo.start(t, ra, de, rho, i, j))
        except Exception as e: print('start', i, j, rho, 'failed', str(e)[:60]); continue
        print('start nights %d,%d rho %d au -> chi2 %.2f %s' % (i, j, rho, c2, {k: round(v, 3) for k, v in fo.elements(x).items()}), flush=True)
        if best is None or c2 < best[2]: best = (x, cov, c2)
        if c2 < 3 * (2 * len(t) - 6) + 5: break
    if best and best[2] < 3 * (2 * len(t) - 6) + 5: break
x, cov, c2 = best; dof = 2 * len(t) - 6; dra, dde = fo.resid(x, t, ra, de, era, ede, weight=False); el = fo.elements(x); p = float(chi2dist.sf(c2, dof))
print('p3 chi2 %.2f, %d degrees of freedom, probability %.4f' % (c2, dof, p)); print('state', np.array2string(x, precision=9), el)
for r, a, b, ea, ed in zip(R, dra, dde, era, ede): print('%-20s %s  dRA %+.3f (%+.1f sig)  dDec %+.3f (%+.1f sig)' % (r['exposure'], r['filter'], a, a / ea, b, b / ed))
loo = []
for n in sorted(set(r['mid_utc'][:10] for r in R)):
    m = np.array([r['mid_utc'][:10] == n for r in R])
    if 2 * (~m).sum() < 6: loo.append(dict(night=n, note='too few positions left')); continue
    xl, cl, c2l = fo.fit(t[~m], ra[~m], de[~m], era[~m], ede[~m], x)
    for k in np.where(m)[0]:
        pr, pd, sa, sd = fo.predict_cov(xl, cl, t[k:k + 1]); da = (ra[k] - pr) * np.cos(np.radians(de[k])) * 3600; dd = (de[k] - pd) * 3600; ta, td = np.hypot(sa, era[k]), np.hypot(sd, ede[k])
        # along the long axis of the prediction ellipse, the per-axis test is weak; also give the chi2 of the miss with the full 2x2 covariance
        loo.append(dict(night=n, exposure=R[k]['exposure'], chi2_others=c2l, dof_others=int(2 * (~m).sum() - 6), miss_ra_arcsec=float(da), miss_dec_arcsec=float(dd), pred_err_ra_arcsec=sa, pred_err_dec_arcsec=sd,
                        sigma_ra=float(da / ta), sigma_dec=float(dd / td), passes=bool(abs(da / ta) < 3 and abs(dd / td) < 3)))
        print('left out %s %s: miss %+.2f %+.2f arcsec, predicted error %.2f %.2f, = %+.1f %+.1f sigma; others chi2 %.1f/%d' % (n, R[k]['exposure'], da, dd, sa, sd, da / ta, dd / td, c2l, 2 * (~m).sum() - 6), flush=True)
json.dump(dict(object='p3', epoch_jd_tdb=fo.T0, frame='barycentric ICRF, au and au/day', state=x.tolist(), cov=cov.tolist(), chi2=c2, dof=dof, chi2_probability=p, elements_heliocentric_ecliptic=el,
               residuals_arcsec=[dict(exposure=r['exposure'], filter=r['filter'], dra_cosdec=float(a), ddec=float(b), sig_ra=float(a / ea), sig_dec=float(b / ed)) for r, a, b, ea, ed in zip(R, dra, dde, era, ede)],
               leave_one_night_out=loo, model='Sun + 8 planets (DE440s positions), test particle, DOP853; topocentric (Blanco) astrometric place, light time iterated'), open(HERE + f'my_orbit_p3{tag}.json', 'w'), indent=1)
