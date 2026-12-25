"""Orbit of A11 from the new and from the old positions, with covariance, and S (3 x long axis of the 1-sigma error) at the dates, with the programs of identity/code.  fit_a11.py NEW.psv OLD.psv OUTDIR"""
import sys, json, numpy as np, core, ours, screen_pos as sp
from scipy.stats import chi2
REF = dict(a=54.1863, e=.353576, i=16.88197, node=304.83165); out = {}; yr = [1950, 1954, 1970, 1982, 1987, 1990, 1995, 2000, 2003, 2005, 2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026.9]; P = {}
for k, f in zip(('new', 'old'), sys.argv[1:3]):
    S, j = ours.data(f); fr, p, c, ok, V = ours.solve(S); X = core.tostate(p, fr.F, fr.o0); el = core.elements(X, fr.t0); n = 2 * len(j) - 6; e = core.off(p, S, fr)
    d = dict(positions=len(j), first=float(j.min()), last=float(j.max()), epoch=fr.t0, state=X.tolist(), p=p.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist(), chi2=float(c), dof=n, chance=float(chi2.sf(c, n)), max_sigma=float(np.abs(e / S.sig).max()), converged=bool(ok), el={a: float(b) for a, b in el.items()}); pr = sp.prep(d); P[k] = pr
    T = 2000 + (sp.DAYS - 2451545) / 365.25; d['S_arcsec'] = {str(y): round(float(pr[3][abs(T - y).argmin()] * 3600), 3) for y in yr}; d['days_S_over_1deg'] = int((pr[3] >= 1).sum() * 2); out[k] = d
    # elements at the reference epoch
    t = 2458392.5; q = core.prop(X[:3], X[3:], fr.t0, np.array([t]), core.P, core.MASS)[0]; d['el_epoch_2458392.5'] = {a: round(float(b), 6) for a, b in core.elements(q, t).items()}
    json.dump({'A11': d}, open(f'{sys.argv[3]}/ours_{k}.json', 'w')); print(k, len(j), 'chi2 %.2f dof %d chance %.3f max sigma %.2f' % (c, n, d['chance'], d['max_sigma']), ok, d['el_epoch_2458392.5'], '\n S', d['S_arcsec'], 'days over 1 deg', d['days_S_over_1deg'])
D = np.degrees(2 * np.arcsin(np.linalg.norm(P['new'][2] - P['old'][2], axis=1) / 2)); T = 2000 + (sp.DAYS - 2451545) / 365.25; m = {str(y): round(float(D[abs(T - y).argmin()] * 3600), 1) for y in yr}; print('new against old place, arcsec', m); print('reference', REF)
json.dump(dict(new={k: out['new'][k] for k in ('positions', 'chi2', 'dof', 'chance', 'max_sigma', 'converged', 'el_epoch_2458392.5', 'S_arcsec', 'days_S_over_1deg')}, old={k: out['old'][k] for k in ('positions', 'chi2', 'dof', 'chance', 'max_sigma', 'converged', 'el_epoch_2458392.5', 'S_arcsec', 'days_S_over_1deg')}, new_minus_old_place_arcsec=m, reference_orbit=REF), open(f'{sys.argv[3]}/error_region.json', 'w'), indent=1)
