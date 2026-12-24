"""Session G: n-body orbit (session F's nb.py: Sun + 8 planets) through the ground positions of the S28 1-3 fast object, each from its own observatory (CTIO for DECam, Haleakala for Pan-STARRS F51).
s28_nbfit.py OBS.json START_FIT.json [leave-one-out]   TESS is not in the fit; the fitted orbit is then compared with the blind TESS peak by tess2.py."""
import sys, json, numpy as np
sys.path.insert(0, '../code_e'); sys.path.insert(0, '../code_F'); sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import nb, archives as A, p1_orbit as P
from scipy.optimize import least_squares
from scipy.stats import chi2 as X2
A.SITES['ctio'] = (-30.16606, -70.81489, 2215.); A.SITES['f51'] = (20.7071, -156.2559, 3052.)
obs = json.load(open(sys.argv[1])); S = json.load(open(sys.argv[2])); y0 = np.array(S['state']); ep = S['epoch_mjd_tdb']
def setup(o):
    tm = np.array([x[0] for x in o]); ob = np.array([nb.earth(P.tdb(np.array([x[0]])))[0] + A.topo('f51' if 'F51' in x[4] else 'ctio', (float(x[0]),))[0] for x in o]); return tm, P.tdb(tm), ob, np.array([x[1] for x in o]), np.array([x[2] for x in o]), np.array([x[3] for x in o])
def fit(o, y_start):
    tm, tt, ob, ra, de, sg = setup(o)
    def res(y):
        f = nb.integrate(y[:3], y[3:], ep, np.r_[tt, ep], rtol=1e-10); a, d, _ = nb.observe(f, tt, ob); return np.r_[((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / sg, (d - de) * 3600 / sg]
    r = least_squares(res, y_start, x_scale=np.r_[np.full(3, 1e-2), np.full(3, 1e-5)], xtol=1e-14, ftol=1e-14); v = res(r.x); n = len(o); return r.x, float(2 * r.cost), v[:n] * sg, v[n:] * sg, np.linalg.inv(r.jac.T @ r.jac)
def predict(y, t_utc, site):
    tt = P.tdb(np.array([t_utc])); ob = nb.earth(tt) + A.topo(site, (float(t_utc),))[0]; f = nb.integrate(y[:3], y[3:], ep, np.r_[tt, ep], rtol=1e-10); a, d, _ = nb.observe(f, tt, ob); return a[0], d[0]
y, ch, rE, rN, C = fit(obs, y0); n = 2 * len(obs) - 6; sp, sv = nb.bodyv(10, ep); el = nb.elements(y[:3] - sp, y[3:] - sv)
print('n-body fit to %d ground positions: chi2 %.2f for %d numbers (%d free), p %.3f; rms %.3f arcsec, largest %.2f' % (len(obs), ch, 2 * len(obs), 6, X2.sf(ch, n), np.sqrt(np.mean(np.r_[rE, rN]**2)), np.abs(np.r_[rE, rN]).max()))
for x, a, b in zip(obs, rE, rN): print('   %-44s E %+.2f N %+.2f (sigma %.1f)' % (x[4][:44], a, b, x[3]))
print('   heliocentric elements at MJD %.2f:' % ep, {k: round(float(v), 4) for k, v in el.items()})
json.dump(dict(state=y.tolist(), epoch_mjd_tdb=ep, cov=C.tolist(), chi2=ch, elements={k: float(v) for k, v in el.items()}, obs=obs, note='n-body, ground positions only (no TESS in the fit)'), open(sys.argv[1].replace('.json', '_nbfit.json'), 'w'), indent=0)
if len(sys.argv) > 3:
    names = sorted({x[4].split()[0] if 'F51' not in x[4] else 'P10RD3k' for x in obs})
    for nm in names:
        keep = [x for x in obs if not x[4].startswith(nm)]; out = [x for x in obs if x[4].startswith(nm)]
        if len(keep) < 4: continue
        yk, chk, *_ = fit(keep, y); a, d = predict(yk, out[0][0], 'f51' if 'F51' in out[0][4] else 'ctio'); print('   leave out %-20s -> fit of the rest chi2 %.2f; it lies E %+.2f N %+.2f arcsec from the prediction' % (nm, chk, (out[0][1] - a) * np.cos(np.radians(d)) * 3600, (out[0][2] - d) * 3600))
