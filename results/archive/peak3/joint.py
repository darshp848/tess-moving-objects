"""Joint orbit: 11 DECam positions + nights that pass here (SDSS 2004, PS1). Residuals, chi2 with and without, state, places for 2026-27."""
import sys, os, json, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import night, eph, fit
from scipy.stats import chi2; from astropy.time import Time
P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'; R = eph.ROOT; d = json.load(open(R + '/results/followup/peak3_final.json')); O = json.load(open(R + '/results/archive/peak3_orbit.json')); t0 = O['epoch']
dec = [dict(jd=q['mjd_mid_utc'] + 2400000.5, ra=q['ra_deg'], dec=q['dec_deg'], se=q['sigma_ra_cosdec_arcsec'], sn=q['sigma_dec_arcsec'], site='W84', tag=q['image']) for q in d['observations']]
N = json.load(open(P + 'nights.json')); new = []
S = json.load(open(P + 'sdss_pos.json')); new.append(dict(jd=S['jd'], ra=S['ra'], dec=S['dec'], se=S['se'], sn=S['sn'], site='645', tag='2004-12-15 SDSS'))
for o in N:
    w = o['inj']; new.append(dict(jd=o['jd_mid'], ra=o['ra'], dec=o['dec'], se=math.hypot(w[0], .015), sn=math.hypot(w[1], .015), site='F51', tag=o['night']))
r = fit.resid(np.array(O['state']), t0, new)[0]; n = len(new); C = np.array(O['cov'])
print('new nights against the 11-position orbit (observed - computed), arcsec')
A, _, c0, _ = fit.fit(O['state'], t0, dec); B, CB, c1, res = fit.fit(O['state'], t0, dec + new)
for i, o in enumerate(new):
    a, e, c, dm = night.place(o['jd'], o['site']); D = np.array([r[i], r[i + n]]); V = c + np.diag([o['se'] ** 2, o['sn'] ** 2]); print(o['tag'], 'E %+.3f N %+.3f' % tuple(D), 'sigma place %.3f %.3f meas %.3f %.3f' % (math.sqrt(c[0, 0]), math.sqrt(c[1, 1]), o['se'], o['sn']), 'chi2 %.2f' % (D @ np.linalg.solve(V, D)), ' after joint fit E %+.3f N %+.3f' % tuple(res[len(dec) + i]))
dof = 2 * n; print('chi2 %.2f (22 numbers) -> %.2f (%d numbers); increase %.2f for %d numbers, probability %.3f; whole fit %d dof probability %.3f' % (c0, c1, 22 + dof, c1 - c0, dof, chi2.sf(c1 - c0, dof), 22 + dof - 6, chi2.sf(c1, 22 + dof - 6)))
el, el0 = eph.elements(B, t0), eph.elements(np.array(O['state']), t0); dr = fit.draw(B, CB, 300); E = [eph.elements(x, t0) for x in dr]; dr0 = fit.draw(np.array(O['state']), C, 300); E0 = [eph.elements(x, t0) for x in dr0]
for k in ('a', 'e', 'i', 'node', 'peri'):
    if k in el: print(k, '%.5f +- %.5f  before %.5f +- %.5f' % (el[k], np.std([x[k] for x in E]), el0[k], np.std([x[k] for x in E0])))
print({k: round(float(v), 5) for k, v in el.items()})
json.dump(dict(name='peak3 joint', epoch=t0, state=list(map(float, B)), cov=CB.tolist(), chi2=c1, n_obs=len(dec) + n, elements_heliocentric={k: float(v) for k, v in el.items()}, new=[dict(o, dE_before=float(r[i]), dN_before=float(r[i + n]), dE_after=float(res[len(dec) + i][0]), dN_after=float(res[len(dec) + i][1])) for i, o in enumerate(new)]), open(P + 'joint.json', 'w'), indent=1)
# leave one night out
for i, o in enumerate(new):
    _, _, c, _ = fit.fit(B, t0, dec + new[:i] + new[i + 1:]); print('without', o['tag'], 'chi2 falls by %.2f' % (c1 - c))
