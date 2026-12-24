"""The main test. How far can each group of nights be moved with one orbit still fitting (3 sigma)? Without and with the new positions, without and with TESS.
Also: which place does a part of the evidence predict for the rest? usage: link_test.py A14|A11"""
import json, sys, numpy as np
from scipy.stats import chi2 as CHI2
from scipy.optimize import brentq
import data, predict; from data import S
def groups(s, use=None):
    f = s.fit(); p, c, cov = f; gr = np.r_[0, np.cumsum(np.diff(s.jd) > 60)] if use is None else use; J = (s.jac(p) / s.sg[:, :, None]).reshape(-1, 6); z = (s.miss(p) / s.sg).ravel(); out = []
    for j in sorted(set(gr[gr >= 0])):
        o = gr == j; E = np.zeros((s.n, 2, 2)); E[o, 0, 0] = 1 / s.sg[o, 0]; E[o, 1, 1] = 1 / s.sg[o, 1]; M = np.c_[J, E.reshape(-1, 2)]; sc = 1 / np.sqrt((M * M).sum(0) + 1e-30); V = np.linalg.pinv((M * sc).T @ (M * sc), rcond=1e-15) * np.outer(sc, sc); w, U = np.linalg.eigh(V[6:, 6:]); x = V @ M.T @ z
        # check by real refits: the group is moved along the worst direction and the orbit fitted again
        def rise(d):
            r0, d0 = s.ra.copy(), s.de.copy(); s.ra[o] += d * U[0, 1] / 3600 / np.cos(np.radians(s.de[o])); s.de[o] += d * U[1, 1] / 3600; F0 = s.Fi; s.Fi = np.array([S.frame(a, b) for a, b in zip(s.ra, s.de)])
            q = s.fit(start=p.copy())[1]; s.ra, s.de, s.Fi = r0, d0, F0; return q - c
        L = 3 * np.sqrt(w[1]); chk = [round(float(rise(k * min(L, 300))), 1) for k in (-1, 1)]
        out.append(dict(group=f'{s.utc[o][0][:10]} to {s.utc[o][-1][:10]}' + (' (TESS)' if s.stn[o][0] == '500' else ''), worst_3sigma_arcsec=round(float(L), 3), best_3sigma_arcsec=round(float(3 * np.sqrt(w[0])), 3), fitted_shift=[round(float(v), 3) for v in x[6:]], refit_chi2_rise_when_moved_by=round(float(min(L, 300)), 2), rise=chk))
    return out, f
def cross(o, known, rest, tess, new=True, terr=10.):
    """orbit from the singles chosen by `known` (and TESS); the place it predicts for the singles chosen by `rest`"""
    s = predict.build(o, tess=tess, sums=False, new=new, pick=None, terr=terr); k = np.array([known(u) or t == '500' for u, t in zip(s.utc, s.stn)]); r = np.array([rest(u) and t != '500' for u, t in zip(s.utc, s.stn)])
    f0 = s.fit(); f = s.fit(k, start=f0[0].copy()); i = np.where(r)[0][:1]; J = s.jac(f[0])[i].reshape(-1, 6); V = J @ f[2] @ J.T; w = np.sqrt(np.linalg.eigvalsh(V)); d = s.miss(f[0])[i][0]; M = V + np.diag(s.sg[i[0]]**2); c = float(d @ np.linalg.solve(M, d))
    return dict(from_=f'{sorted({u[:4] for u, a, t in zip(s.utc, k, s.stn) if a and t != "500"})}' + (' + TESS' if tess else ''), to=s.utc[i[0]][:10], miss_E_N=[round(float(v), 2) for v in d], error_long_short=[round(float(w[1]), 2), round(float(w[0]), 2)], chance=round(float(CHI2.sf(c, 2)), 3))
if __name__ == '__main__':
    o = sys.argv[1]; R = {}
    cases = [('old singles', False, False), ('old singles + TESS', False, True)] + ([('old + new singles', True, False), ('old + new singles + TESS', True, True)] if data.new(o) else [])
    for name, nw, ts in cases:
        s = predict.build(o, tess=ts, sums=False, new=nw); g = np.r_[0, np.cumsum(np.diff(s.jd) > 60)]
        if ts:   # TESS places are groups of their own
            t = s.stn == '500'; g = np.where(t, 100 + (s.jd > 2459300), 0); y = [int(u[:4]) * (not a) for u, a in zip(s.utc, t)]; g = np.where(t, g, np.unique(y, return_inverse=True)[1])
        G, f = groups(s, g); dof = 2 * s.n - 6; e = s.el(f[0]); R[name] = dict(positions=s.n, chi2=round(f[1], 2), dof=dof, chance=round(float(CHI2.sf(f[1], dof)), 3), a=round(float(e['a']), 3), e=round(float(e['e']), 4), i=round(float(e['i']), 4), groups=G)
        print('\n##', name, {k: v for k, v in R[name].items() if k != 'groups'}); [print('  ', q) for q in G]
        if nw: m = s.miss(f[0]); print('   residuals', [(u[:16], b, *np.round(v, 3)) for u, b, v in zip(s.utc, s.stn, m)])
    yrs = sorted({q[0][:4] for q in data.singles(o) + data.new(o)}); old = sorted({q[0][:4] for q in data.singles(o)}); R['predictions'] = []
    for ts in (False, True):
        for y in yrs:
            for kn in ([yrs] if y not in old else [old, yrs]):
                k = [a for a in kn if a != y]
                if not k: continue
                try: q = cross(o, lambda u: u[:4] in k, lambda u: u[:4] == y, ts)
                except Exception as ex: q = dict(from_=str(k), to=y, error=repr(ex)[:80])
                if q not in R['predictions']: R['predictions'].append(q); print(q)
    json.dump(R, open(data.ROOT / f'link/work/link_test_{o}.json', 'w'), indent=1)
