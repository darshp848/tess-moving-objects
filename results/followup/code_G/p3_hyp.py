"""p3_hyp.py : each single-exposure candidate of 2022-06-29 g inside the ellipse (S/N 5 to 30) is taken as a hypothesis: its position is refined (Gaussian fit, star width),
then N-body refit of TESS + 2019 + that position, then the predicted places in the 2022-09-10 and 2022-10-09 z exposures. No pixel of those is read here. Writes hyp.json."""
import p3_env, pix, json, numpy as np, p3_multi as M
import p3_nbody_e as nb
from scipy.optimize import least_squares
d = json.load(open(p3_env.W + 'multi_jun22.json')); P = json.load(open(p3_env.W + 'pred_years.json')); im = 'c4d_220629_093412'; pr = d[im]['pred']; iv = np.linalg.inv(np.array(pr['cov'])); obs = json.load(open(p3_env.W + 'obs3.json')); out = []
T = ['c4d_220910_041234', 'c4d_220910_044242', 'c4d_221009_022232', 'c4d_221009_024828', 'c4d_221009_024630']
for q in d[im]['cand']:
    v = np.array(q[:2])
    if not (5 <= q[2] < 30) or v @ iv @ v > 5.99: continue
    G, B, w, sg, s = M.smap('ls-dr11', q[5], True); n = 6; xi, yi = q[6], q[7]; b = s[yi - n:yi + n + 1, xi - n:xi + n + 1]; yy, xx = np.indices(b.shape) - n; no = 1.48 * np.median(abs(b - np.median(b)))
    r = least_squares(lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / sg**2) + p[3] - b) / no).ravel(), [b[n, n], 0, 0, 0]); C = np.linalg.inv(r.jac.T @ r.jac); ra, de = map(float, w.all_pix2world(xi + r.x[1], yi + r.x[2], 0)); er = float(np.hypot(*np.sqrt(np.diag(C))[1:3]) * .262 / 1.414)
    o = obs + [[pr['mjd'], ra, de, max(.2, er), '220629_g']]; f = nb.nfit('p3', o); Pl, S = nb.where(f, [P[t]['mjd'] for t in T]); h = dict(cand=q[:5], ra=ra, dec=de, err=er, sn_amp=float(r.x[0] / np.sqrt(C[0, 0])), chi2=f['chi'], el=f['el'], resid=f['res'].round(3).tolist(), pred={})
    print('candidate E %.1f N %.1f S/N %.1f -> RA %.6f Dec %.6f +- %.2f; refit chi2 %.2f a %.2f e %.3f i %.2f q %.2f' % (q[0], q[1], q[2], ra, de, er, f['chi'], f['el']['a'], f['el']['e'], f['el']['i'], f['el']['q']), 'residuals', f['res'].round(2).tolist())
    for t, (a, dd) in zip(T, Pl):
        c = np.cos(np.radians(dd[0])); V = np.cov(np.array([(a - a[0]) * c, dd - dd[0]]) * 3600) + .04 * np.eye(2); ww = np.sqrt(np.linalg.eigvalsh(V)); h['pred'][t] = dict(ra=float(a[0]), dec=float(dd[0]), cov=V.tolist(), ax=[float(ww[1]), float(ww[0])], mjd=P[t]['mjd'], filt='z'); print('    %s RA %.5f Dec %.5f 1 sigma %.1f x %.1f arcsec' % (t, a[0], dd[0], ww[1], ww[0]))
    out.append(h)
json.dump(out, open(p3_env.W + 'hyp.json', 'w'))
