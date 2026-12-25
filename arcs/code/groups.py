"""How far can each group of nights (gap of 60 days or more) be moved with one orbit still fitting within 3 sigma? Before and after; also size and shape with 3-sigma range at one epoch, place in April 2027. usage: groups.py OBJ"""
import sys, json, numpy as np, pred; from scipy.stats import chi2; S = pred.S; o = sys.argv[1]; R = {}; EP = None
for name, nw in (('old', False), ('old + new', True)):
    s, f = pred.fit(o, nw)
    if EP is None: EP = s.t0
    s.ep = EP; p, c, cov = f; dof = 2 * s.n - 6; J = (s.jac(p) / s.sg[:, :, None]).reshape(-1, 6); z = (s.miss(p) / s.sg).ravel(); gr = np.r_[0, np.cumsum(np.diff(s.jd) > 60)]; G = []
    for j in range(gr.max() + 1):
        k = gr == j; E = np.zeros((s.n, 2, 2)); E[k, 0, 0] = 1 / s.sg[k, 0]; E[k, 1, 1] = 1 / s.sg[k, 1]; M = np.c_[J, E.reshape(-1, 2)]; sc = 1 / np.sqrt((M * M).sum(0) + 1e-30); V = np.linalg.pinv((M * sc).T @ (M * sc), rcond=1e-15) * np.outer(sc, sc); w, U = np.linalg.eigh(V[6:, 6:]); x = V @ M.T @ z
        G.append(dict(group=f'{s.utc[k][0][:10]} to {s.utc[k][-1][:10]}', nights=len(set(s.night[k])), shift_3sigma_arcsec=round(float(3 * np.sqrt(w[1])), 2), across=round(float(3 * np.sqrt(w[0])), 2), fitted=[round(float(v), 3) for v in x[6:]], fitted_sigma=round(float(np.sqrt(x[6:] @ np.linalg.solve(V[6:, 6:], x[6:]))), 1)))
    left = [];
    for n in range(s.nights):
        k = s.night == n
        if s.nights < 4: break
        g = s.fit(~k, start=p.copy()); q = s.predict(g, np.where(k)[0], s.nights); left.append(dict(night=s.label(n), miss=round(q['miss'], 3), expected=round(q['pred_err'], 3), chance=round(q['p'], 3)))
    rg, _ = S.ranges(s, f, n=200); t = '2027-04-15T00:00:00'; ra, de, C = pred.at(s, f, [t], ['500']); el = s.el(p); L = np.linalg.cholesky(cov * np.outer(1/s.STEP, 1/s.STEP) + 0) if False else None; D = 1 / np.sqrt(np.diag(cov)); w, U = np.linalg.eigh(cov * np.outer(D, D)); rn = np.random.default_rng(1).normal(size=(300, 6)); P = p + (rn * np.sqrt(np.maximum(w, 0))) @ U.T / D; e = [s.el(q) for q in P]
    R[name] = dict(positions=s.n, nights=s.nights, first=s.utc[0], last=s.utc[-1], chi2=round(c, 2), dof=dof, chance=round(float(chi2.sf(c, dof)), 4), rms_arcsec=round(float(np.sqrt((s.miss(p)**2).mean())), 4), largest_residual_sigma=round(float(abs(z).max()), 2), epoch_jd_tdb=float(EP), elements={k: [round(float(el[k]), 6), round(float(np.std([a[k] for a in e])), 6)] for k in el}, range_3sigma={k: np.round(v[1:], 5).tolist() for k, v in rg.items()}, groups=G, nights_left_out=left, april_2027=dict(utc=t, ra=round(float(ra[0]), 5), dec=round(float(de[0]), 5), err=np.round(np.sqrt(np.linalg.eigvalsh(C[0]))[::-1], 3).tolist())); r = R[name]
    print('\n##', o, name, {k: r[k] for k in ('positions', 'nights', 'first', 'last', 'chi2', 'dof', 'chance', 'rms_arcsec', 'largest_residual_sigma')}, '\n  ', r['elements'], '\n  ', r['range_3sigma'], '\n  ', r['april_2027']); [print('   ', g) for g in G]; print('   worst nights left out', sorted(left, key=lambda q: q['chance'])[:4])
json.dump(R, open(pred.R / f'work/{o}_orbit.json', 'w'), indent=1)
