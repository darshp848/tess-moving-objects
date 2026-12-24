"""Step 3a: orbit from each sector alone. Grid over distance and radial speed, other four fitted. usage: fit1.py SECTOR"""
import sys, json, numpy as np, orb
from scipy.optimize import least_squares
sec = int(sys.argv[1]); data = orb.load_normal(sec)
t0 = float(np.mean(data['t'])); obs0 = orb.Obs(data['geo'])(np.array([t0]))[0]
P = orb.Prop(t0, data['t'].min() - 1, data['t'].max() + 1, h=2.0)
# start: linear fit of ra, dec
dt = data['t'] - t0
cra = np.polyfit(dt, data['ra'], 1); cde = np.polyfit(dt, data['dec'], 1)
start = np.array([cra[1], cde[1], cra[0] * np.cos(np.radians(cde[1])), cde[0]])
dists = np.geomspace(4, 80, 61); rds = np.linspace(-15, 15, 31) / orb.KMS
out = []
def f4(u, dist, rd):
    par = np.r_[u, dist, rd]; s = orb.state_from(par, t0, obs0); P.run(s)
    r, _, _ = orb.resid(P, data); return r[:, 0, :].ravel()
for dist in dists:
    u = start.copy()
    for rd in rds:
        o = least_squares(f4, u, args=(dist, rd), x_scale=[1e-3, 1e-3, 1e-4, 1e-4], method='lm')
        s = orb.state_from(np.r_[o.x, dist, rd], t0, obs0); el = orb.elements(s, t0); elb = orb.elements(s, t0, helio=False)
        out.append([dist, rd * orb.KMS, float(2 * o.cost), *o.x, float(el['inv_a'][0]), float(el['e'][0]), float(el['q'][0]), float(el['i'][0]), float(el['r'][0]), float(el['rdot'][0]), float(elb['inv_a'][0])])
out = np.array(out); np.save(f'fit1_s{sec}.npy', out)
c2 = out[:, 2]; b = c2.argmin(); ndof = 2 * len(data['t']) - 6
print('sector', sec, 'points', len(data['t']), 'best chi2', c2[b], 'dof', ndof, 'at dist', out[b, 0], 'rdot_obs km/s', out[b, 1], 'e', out[b, 8], 'q', out[b, 9], 'i', out[b, 10])
ok = c2 < c2[b] + 6.2
summ = dict(sector=sec, t0=t0, n_points=int(len(data['t'])), best_chi2=float(c2[b]), dof=ndof, best=dict(dist=float(out[b, 0]), e=float(out[b, 8]), q=float(out[b, 9]), i=float(out[b, 10])))
for name, k in [('forward_bound', (out[:, 10] < 90) & (out[:, 8] < 1)), ('forward_unbound', (out[:, 10] < 90) & (out[:, 8] >= 1)), ('backward_bound', (out[:, 10] >= 90) & (out[:, 8] < 1)), ('backward_unbound', (out[:, 10] >= 90) & (out[:, 8] >= 1))]:
    kk = k & ok
    summ[name] = dict(best_chi2=float(c2[k].min()) if k.any() else None, allowed=bool(kk.any()), n_grid=int(kk.sum()),
                      dist=[float(out[kk, 0].min()), float(out[kk, 0].max())] if kk.any() else None, q=[float(out[kk, 9].min()), float(out[kk, 9].max())] if kk.any() else None,
                      e=[float(out[kk, 8].min()), float(out[kk, 8].max())] if kk.any() else None, i=[float(out[kk, 10].min()), float(out[kk, 10].max())] if kk.any() else None)
    print(name, summ[name])
summ['dist_range_all'] = [float(out[ok, 0].min()), float(out[ok, 0].max())]
# profile over distance
prof = [(float(dd), float(c2[out[:, 0] == dd].min())) for dd in dists]; summ['profile_dist_chi2'] = prof
json.dump(summ, open(f'fit1_s{sec}.json', 'w'), indent=1)
