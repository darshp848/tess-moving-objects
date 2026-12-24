"""Step 3b: one orbit through both sectors. Free six-number fit from many starts, then sampling."""
import json, numpy as np, orb
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2d
d11 = orb.load_normal(11); d37 = orb.load_normal(37)
g = np.load('fit1_s11.npy'); s11 = json.load(open('fit1_s11.json')); t0 = s11['t0']
obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
P = orb.Prop(t0, d11['t'].min() - 1, d37['t'].max() + 1, h=4.0)
def res_all(par):
    par = np.atleast_2d(par); P.run(orb.state_from(par, t0, obs0))
    r1, _, _ = orb.resid(P, d11); r2, _, _ = orb.resid(P, d37)
    return np.concatenate([r1, r2], axis=0)  # (M, N, 2)
def f(u): return res_all(u)[:, 0, :].ravel()
# starts: every S11-alone grid orbit, ranked by how close it comes to the S37 track (no chi2 cut on S11 so that forward orbits get a start too)
pars = np.c_[g[:, 3:7], g[:, 0], g[:, 1] / orb.KMS]
R = res_all(pars); c_all = (R ** 2).sum(axis=(0, 2))
order = np.argsort(c_all)
cls = lambda e, i: ('forward' if i < 90 else 'backward') + ('_bound' if e < 1 else '_unbound')
starts = list(order[:12])
for name in ('forward_bound', 'forward_unbound', 'backward_bound', 'backward_unbound'):
    k = [j for j in order if cls(g[j, 8], g[j, 10]) == name][:8]; starts += k
sols = []
xs = [1e-3, 1e-3, 1e-4, 1e-4, 1.0, 1e-3]
for j in dict.fromkeys(starts):
    try:
        o = least_squares(f, pars[j], x_scale=xs, method='trf', max_nfev=200)
    except Exception as e: continue
    s = orb.state_from(o.x, t0, obs0); el = orb.elements(s, t0); 
    sols.append(dict(start_class=cls(g[j, 8], g[j, 10]), chi2=float(2 * o.cost), par=o.x.tolist(), e=float(el['e'][0]), i=float(el['i'][0]), q=float(el['q'][0]), inv_a=float(el['inv_a'][0]), cls=cls(float(el['e'][0]), float(el['i'][0]))))
    print(sols[-1]['start_class'], '->', sols[-1]['cls'], 'chi2', round(sols[-1]['chi2'], 2), 'e', round(sols[-1]['e'], 4), 'q', round(sols[-1]['q'], 3), 'i', round(sols[-1]['i'], 2), flush=True)
best = min(sols, key=lambda s: s['chi2']); ndof = 2 * (len(d11['t']) + len(d37['t'])) - 6
o = least_squares(f, best['par'], x_scale=xs, method='trf', max_nfev=400, xtol=1e-14, ftol=1e-14)
Jm = o.jac; cov = np.linalg.inv(Jm.T @ Jm); x0 = o.x; c0 = 2 * o.cost
print('best chi2', c0, 'dof', ndof, 'p', chi2d.sf(c0, ndof))
# sampling: parallel Metropolis chains with the fit covariance as proposal
rng = np.random.default_rng(3); N = 256; L = np.linalg.cholesky(cov)
x = x0 + (rng.standard_normal((N, 6)) @ L.T); c = (res_all(x) ** 2).sum(axis=(0, 2)); keep = []; acc = 0
for it in range(400):
    y = x + 0.7 * (rng.standard_normal((N, 6)) @ L.T); cy = (res_all(y) ** 2).sum(axis=(0, 2))
    a = np.log(rng.uniform(size=N)) < -(cy - c) / 2; x[a] = y[a]; c[a] = cy[a]; acc += a.mean()
    if it >= 100 and it % 5 == 0: keep.append(np.c_[x, c])
S = np.concatenate(keep); print('samples', len(S), 'acceptance', acc / 400, 'chi2 min in chain', S[:, 6].min())
np.save(orb.D + 'samples_joint.npy', S)
st = orb.state_from(S[:, :6], t0, obs0); eh = orb.elements(st, t0); eb = orb.elements(st, t0, helio=False)
def pct(v): return [float(np.percentile(v, q)) for q in (0.135, 2.5, 16, 50, 84, 97.5, 99.865)]
sb = orb.state_from(x0, t0, obs0); ehb = orb.elements(sb, t0); ebb = orb.elements(sb, t0, helio=False)
summ = dict(t0=t0, chi2=float(c0), dof=ndof, p=float(chi2d.sf(c0, ndof)), par=x0.tolist(), par_err=np.sqrt(np.diag(cov)).tolist(), state_bary=sb[0].tolist(),
            helio_best={k: float(v[0]) for k, v in ehb.items()}, bary_best={k: float(v[0]) for k, v in ebb.items()},
            helio_pct={k: pct(eh[k]) for k in ('inv_a', 'e', 'q', 'i', 'node', 'peri', 'r', 'rdot')}, bary_pct={k: pct(eb[k]) for k in ('inv_a', 'e', 'q', 'i')},
            frac_e_gt_1_helio=float((eh['e'] > 1).mean()), frac_inva_neg_bary=float((eb['inv_a'] < 0).mean()),
            inv_a_bary_mean_sd=[float(eb['inv_a'].mean()), float(eb['inv_a'].std())], inv_a_helio_mean_sd=[float(eh['inv_a'].mean()), float(eh['inv_a'].std())],
            e_mean_sd=[float(eh['e'].mean()), float(eh['e'].std())], q_mean_sd=[float(eh['q'].mean()), float(eh['q'].std())], i_mean_sd=[float(eh['i'].mean()), float(eh['i'].std())],
            class_best={n: (min([s['chi2'] for s in sols if s['cls'] == n]) if any(s['cls'] == n for s in sols) else None) for n in ('forward_bound', 'forward_unbound', 'backward_bound', 'backward_unbound')}, sols=sols)
# residuals of the best fit per point, px
r = res_all(x0)[:, 0, :]; summ['resid_sigma'] = r.tolist(); summ['chi2_s11'] = float((r[:len(d11['t'])] ** 2).sum()); summ['chi2_s37'] = float((r[len(d11['t']):] ** 2).sum())
json.dump(summ, open('fit2.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in summ.items() if k not in ('sols', 'resid_sigma')}, indent=1))
