"""Reviewer's orbit fit to the reviewer's own positions only, then the TESS track test."""
import json, sys, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import eph
from scipy.optimize import least_squares
W = '/home/user/work/fu_review/'
M = [m for m in json.load(open(W + 'meas.json')) if 'ra' in m and m['peak_sn'] >= 5 and m.get('use', True)]
print(len(M), 'positions used')
obs = [eph.site_bary(m['mjd_header_mid']) for m in M]
ra = np.array([m['ra'] for m in M]); de = np.array([m['dec'] for m in M]); sg = np.array([max(m['pos_err_arcsec'], 0.03) for m in M])
T0 = 2458395.5
def resid(s, w=True):
    p = np.array(eph.places(s, T0, obs))
    r = np.r_[(p[:, 0] - ra) * np.cos(np.radians(de)) * 3600, (p[:, 1] - de) * 3600]
    return r / np.r_[sg, sg] if w else r
# start: no use of the claimed state. Direction of the image nearest T0, a grid of distances, circular speed.
k = int(np.argmin([abs(o[1] - T0) for o in obs])); u = np.array([np.cos(np.radians(de[k])) * np.cos(np.radians(ra[k])), np.cos(np.radians(de[k])) * np.sin(np.radians(ra[k])), np.sin(np.radians(de[k]))])
eps = np.radians(23.4392911); pole = np.array([0, -np.sin(eps), np.cos(eps)])
best = None
for dist in (25., 35., 50., 70.):
    x = obs[k][0] + dist * u; r = np.linalg.norm(x); t = np.cross(pole, x); t /= np.linalg.norm(t); v = t * np.sqrt(eph.GM[0] / r)
    try: f = least_squares(resid, np.r_[x, v], x_scale=np.r_[[1, 1, 1], [1e-4] * 3], max_nfev=60)
    except Exception as e: print('start', dist, 'failed', repr(e)[:80]); continue
    print('start %.0f au: chi2 %.2f nfev %d' % (dist, 2 * f.cost, f.nfev), flush=True)
    if best is None or f.cost < best.cost: best = f
    if 2 * f.cost < 3 * 2 * len(M): break
f = best; s = f.x
r = resid(s, False); n = len(M)
J = f.jac; cov = np.linalg.inv(J.T @ J) * max(1, 2 * f.cost / (2 * n - 6))
def elements(s, jd):
    sun = np.r_[eph.bpos(10, jd), np.asarray(eph.K[0, 10].compute_and_differentiate(jd)[1]) / eph.AU]
    x = s[:3] - sun[:3]; v = s[3:] - sun[3:]; c, sn = np.cos(eps), np.sin(eps); R = np.array([[1, 0, 0], [0, c, sn], [0, -sn, c]]); x = R @ x; v = R @ v
    mu = eph.GM[0]; rr = np.linalg.norm(x); h = np.cross(x, v); e_ = np.cross(v, h) / mu - x / rr; e = np.linalg.norm(e_); a = 1 / (2 / rr - v @ v / mu)
    i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); nd = np.cross([0, 0, 1], h); node = np.degrees(np.arctan2(nd[1], nd[0])) % 360
    peri = np.degrees(np.arccos(np.clip(nd @ e_ / np.linalg.norm(nd) / e, -1, 1))); peri = 360 - peri if e_[2] < 0 else peri
    nu = np.arccos(np.clip(e_ @ x / e / rr, -1, 1)); nu = 2 * np.pi - nu if x @ v < 0 else nu
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); Mm = np.degrees(E - e * np.sin(E)) % 360
    return dict(a=a, e=e, i=i, node=node, peri=peri, M=Mm, q=a * (1 - e), r=rr)
el = elements(s, T0)
rng = np.random.default_rng(1); dr = rng.multivariate_normal(s, cov, 300); E = [elements(d, T0) for d in dr]
sig = {k: float(np.std([e[k] for e in E])) for k in el}
out = dict(epoch_jd_tdb=T0, state_bary_icrf_au_aud=[float(v) for v in s], elements_helio_ecl_J2000=el, sigma=sig, n=n, chi2=float(2 * f.cost), rms_arcsec=float(np.sqrt(np.mean(r**2))),
           resid=[dict(image=m['image'], d_ra=float(r[i]), d_dec=float(r[i + n])) for i, m in enumerate(M)])
claim = json.load(open(W + 'input.json'))['state']
out['state_minus_claim'] = [float(a - b) for a, b in zip(s, claim)]
# TESS track: straight line fit to model positions seen from the spacecraft, JD 2458382.105 to 2458409.334
sys.path.insert(0, '/home/user/tess-moving-objects/tools/c'); import ephem as TE
ts = np.linspace(2458382.105, 2458409.334, 60); ob = [(np.asarray(TE.tess(np.array([t]))).reshape(-1)[:3], t) for t in ts]
def track(state):
    p = np.array(eph.places(state, T0, ob)); tm = ts.mean(); d0 = np.median(p[:, 1]); c = np.cos(np.radians(d0))
    A = np.c_[np.ones(len(ts)), ts - tm]; fx = np.linalg.lstsq(A, p[:, 0], rcond=None)[0]; fy = np.linalg.lstsq(A, p[:, 1], rcond=None)[0]
    return dict(ra_mid=float(fx[0]), dec_mid=float(fy[0]), rate_ra_cosdec=float(fx[1] * 3600 * np.cos(np.radians(fy[0]))), rate_dec=float(fy[1] * 3600), dist=float(np.mean(p[:, 2])))
tr = track(s); T = dict(ra=16.94192, dec=-13.06126, rra=-74.81, rde=-27.12)
tr['minus_tess_arcsec'] = [float((tr['ra_mid'] - T['ra']) * np.cos(np.radians(T['dec'])) * 3600), float((tr['dec_mid'] - T['dec']) * 3600)]
tr['rate_minus_tess'] = [tr['rate_ra_cosdec'] - T['rra'], tr['rate_dec'] - T['rde']]
ge = [(eph.earth(t), t) for t in ts]; tg = track(s) if False else None
out['tess_track_from_my_orbit'] = tr
trs = [track(d) for d in dr[:40]]; out['tess_track_sigma_arcsec'] = [float(np.std([t['ra_mid'] for t in trs]) * 3600), float(np.std([t['dec_mid'] for t in trs]) * 3600)]
json.dump(out, open(W + 'myorbit.json', 'w'), indent=1)
print(json.dumps({k: out[k] for k in out if k != 'resid'}, indent=1))
for x in out['resid']: print(x['image'], '%.3f %.3f' % (x['d_ra'], x['d_dec']))
