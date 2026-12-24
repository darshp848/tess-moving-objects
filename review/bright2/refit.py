"""Refit: the six TESS places (20 arcsec, seen from TESS) plus ground positions (seen from Cerro Tololo). Writes an orbit file for ext_search.py.
Usage: refit.py TAG  mjd_utc,ra,dec,sigma [more ...]"""
import sys, os, json, numpy as np
from scipy.stats import chi2 as CH2
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit, tessorbit as T
def run(ground, tag=None, tess_sig=20.0, use_tess=True):
    t, ra, de = T.pts(['S1', 'S29']); O = T.tess_pos(t); J0 = json.load(open(HERE + 'tess_orbits.json'))['S1+S29']; x0 = np.array(J0['state']); t0 = J0['epoch_jd_tdb']
    gj = np.array([g[0] + 2400000.5 for g in ground]); gra = np.array([g[1] for g in ground]); gde = np.array([g[2] for g in ground]); gs = np.array([g[3] for g in ground])
    sc = np.array([1e-3] * 3 + [1e-6] * 3)
    def f(p, split=False):
        x = x0 + p * sc; out = []
        if use_tess: a, b, _ = T.model(x, t0, t, O); out += [(ra - a) * np.cos(np.radians(de)) * 3600 / tess_sig, (de - b) * 3600 / tess_sig]
        if len(gj): a2, b2, _ = orbit.predict(gj, x0=x, t0=t0); out += [(gra - a2) * np.cos(np.radians(gde)) * 3600 / gs, (gde - b2) * 3600 / gs]
        return out if split else np.concatenate(out)
    p = np.zeros(6)
    for _ in range(60):
        r_ = f(p); J = np.zeros((len(r_), 6)); h = 0.05
        for i in range(6): dp = np.zeros(6); dp[i] = h; J[:, i] = (f(p + dp) - f(p - dp)) / (2 * h)
        st = np.linalg.lstsq(J, -r_, rcond=1e-12)[0]; lam = 1.0
        while lam > 1e-4 and (f(p + lam * st) ** 2).sum() > (r_ ** 2).sum(): lam /= 2
        if lam <= 1e-4: break
        p = p + lam * st
        if abs(lam * st).max() < 1e-5: break
    r_ = f(p); x = x0 + p * sc; U, s_, Vt = np.linalg.svd(J, full_matrices=False); C = (Vt.T * (1 / s_ ** 2)) @ Vt * np.outer(sc, sc); chi = float((r_ ** 2).sum()); dof = len(r_) - 6
    parts = f(p, True); el = T.helio_elements(x, t0)
    res = dict(state=x.tolist(), epoch_jd_tdb=t0, cov=C.tolist(), chi2=chi, dof=dof, p=float(CH2.sf(chi, dof)) if dof > 0 else None, elements_heliocentric=el,
               tess_resid_arcsec=(np.c_[parts[0], parts[1]] * tess_sig).tolist() if use_tess else None, ground_resid_arcsec=(np.c_[parts[-2] * gs, parts[-1] * gs]).tolist() if len(gj) else None)
    if tag: json.dump(dict(orbit=res, ground=ground), open(HERE + f'orbit_{tag}.json', 'w'), indent=1)
    return res
if __name__ == '__main__':
    tag = sys.argv[1]; ground = [tuple(float(v) for v in a.split(',')) for a in sys.argv[2:]]
    r = run(ground, tag); print(tag, 'chi2 %.2f for %d dof, p %s' % (r['chi2'], r['dof'], r['p'] and round(r['p'], 4)), {k: round(v, 4) for k, v in r['elements_heliocentric'].items()})
    print('   TESS residuals (arcsec):', np.round(r['tess_resid_arcsec'], 1).tolist()); print('   ground residuals:', np.round(r['ground_resid_arcsec'], 2).tolist())
