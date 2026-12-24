import json, numpy as np, orb
from scipy.optimize import least_squares
O = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_itf.json'))['observations']
jd = np.array([orb.parse_mpc_date(o['utc']) for o in O]); rd = np.array([orb.sex(o['ra'], o['dec']) for o in O]); site = [o['site'] for o in O]
SIG = 0.2
o0, tdb0 = orb.observer(jd[:1], site[0]); o1, _ = orb.observer(jd[:1] + 1e-3, site[0]); o0 = o0[:, 0]; ov = (orb.earth(tdb0 + .5)[:, 0] - orb.earth(tdb0 - .5)[:, 0])
def state(p):
    a, d, ad, dd, rho, rhd = p; a = np.radians(a); d = np.radians(d)
    n = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]); ea = np.array([-np.sin(a), np.cos(a), 0]); ed = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    return np.concatenate([o0 + rho * n, ov + rhd * n + rho * np.radians(ad / 3600) * ea + rho * np.radians(dd / 3600) * ed]), tdb0[0] - rho / 173.1446
def resid(p):
    st, t0 = state(p); f = orb.integrate(st, t0, t0 - 2, t0 + 30); out = []
    for s in set(site):
        m = np.array([x == s for x in site]); r, d, _ = orb.radec(f, jd[m], s)
        out += list((rd[m, 0] - r) * np.cos(np.radians(d)) * 3600 / SIG) + list((rd[m, 1] - d) * 3600 / SIG)
    return np.array(out)
# ZTF orbit values of rho, rhodot at the same time
S = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_years.json'))['all']
f = orb.integrate(np.array(S['barycentric_icrf_state']), S['epoch_jd_tdb'], 2458300., 2461500.)
_, _, rz = orb.radec(f, jd[:1], site[0]); _, _, rz2 = orb.radec(f, jd[:1] + 1, site[0]); print('ZTF orbit: rho', rz, 'rhodot au/d', rz2 - rz)
p0 = [rd[0, 0], rd[0, 1], -150., -5., 17.6, 0.]
out = {}
# free fit
r = least_squares(lambda p: resid(p), p0, x_scale=[1e-4, 1e-4, 1, 1, 1, 1e-3]); print('free 6-par fit chi2', (r.fun**2).sum(), 'rho', r.x[4], 'rhodot', r.x[5]); st, t0 = state(r.x); print(orb.elements(st, t0))
try:
    J = r.jac; C = np.linalg.inv(J.T @ J); print('formal sigma rho', C[4, 4]**.5, 'rhodot', C[5, 5]**.5)
except Exception as e: print(e)
grid = []
for rho in [5, 8, 10, 12, 14, 15, 16, 17, 17.3, 17.608, 18, 18.5, 19, 20, 22, 25, 30, 40, 60]:
    for rhd in [-0.004, -0.002, -0.001, 0, float(rz2[0] - rz[0]), 0.001, 0.002, 0.004]:
        q = least_squares(lambda p: resid(list(p) + [rho, rhd]), p0[:4], x_scale=[1e-4, 1e-4, 1, 1]); st, t0 = state(list(q.x) + [rho, rhd]); el = orb.elements(st, t0)
        grid.append(dict(rho=rho, rhodot=rhd, chi2=float((q.fun**2).sum()), a=float(el['a']), e=float(el['e']), i=float(el['i']), node=float(el['node'])))
        print(f"rho {rho:6.2f} rhodot {rhd:+.5f} chi2 {grid[-1]['chi2']:8.2f} a {el['a']:9.2f} e {el['e']:.3f} i {el['i']:.2f} node {el['node']:.2f}", flush=True)
json.dump(grid, open('step1b_grid.json', 'w'))
