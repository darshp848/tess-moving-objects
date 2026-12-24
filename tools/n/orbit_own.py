"""Worker N: a second, separate orbit fit of the S9 + S35 + S62 object.  Shares with session P's fit only the pipeline's peaks and the table of TESS positions from JPL.
Data: three points of each track (first bin, middle, last bin) turned into RA, Dec with the coordinate solution of the image header (astropy).  Error 0.2 px = 4.2" for each coordinate.
Model: state at the middle epoch, Sun and four giant planets (astropy's built-in ephemeris), RK4 with 2-day steps around the centre of mass, light time.
usage: cd /home/user/run; python /path/tools/n/orbit_own.py        (S89 joins by itself when its result file is there and N_WITH89=1)"""
import json, glob, sys, os, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path[:0] = ['.', '/home/user/revp/tools/c']
from search.load import get_wcs
import ephem
from scipy.optimize import least_squares; import astropy.time as at, astropy.coordinates as ac
R = '/home/user/tess-moving-objects/results/'; K = .01720209895; GM = K * K; C = 173.144633
M = dict(sun=1., jupiter=1 / 1047.3486, saturn=1 / 3497.898, uranus=1 / 22902.98, neptune=1 / 19412.24)
P = [('s0009_1_1', 313.4, 692.8), ('s0035_2_3', 1375.1, 540.1), ('s0062_2_4', 371.2, 1676.5)] + ([('s0089_2_1', 926.5, 971.6)] if os.environ.get('N_WITH89') else [])
J, S, O = [], [], []
for n, x, y in P:
    r = json.load(open(glob.glob(R + f'part-*/{n}.json')[0])); h = min(r['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); w = get_wcs(json.load(open(f'data/small/{n}/meta.json'))); b = json.load(open(f'data/small/{n}/t_fast.json')); b = np.ravel(b['t'] if isinstance(b, dict) else b)
    t = np.array([b.min(), r['tref'], b.max()]) + 2457000; a = w.all_pix2world([h['ends'][0], [h['x'], h['y']], h['ends'][1]], 0); J += t.tolist(); S += a.tolist(); O += ephem.tess(t).tolist()
J, S, O = map(np.array, (J, S, O)); T0 = J.mean(); u = np.c_[np.cos(np.radians(S[:, 1])) * np.cos(np.radians(S[:, 0])), np.cos(np.radians(S[:, 1])) * np.sin(np.radians(S[:, 0])), np.sin(np.radians(S[:, 1]))]
E = np.c_[-np.sin(np.radians(S[:, 0])), np.cos(np.radians(S[:, 0])), 0 * S[:, 0]]; N = np.cross(u, E); H = 2.; lo = 2456200. if os.environ.get('N_EPH') else 2457780.; g = np.arange(lo, 2461500., H / 2)
B = {k: ac.get_body_barycentric(k, at.Time(g, format='jd', scale='tdb')).xyz.to('au').value.T for k in M}; i0 = int(round((T0 - lo) / H)) * 2; T0 = g[i0]
def acc(p, i): return sum(GM * m * (B[k][i] - p) / np.linalg.norm(B[k][i] - p) ** 3 for k, m in M.items())
LIM = [J.min() - 12, J.max() + 12]
def path(s):
    X = np.full((len(g[::2]), 6), np.nan); X[i0 // 2] = s
    for sg in (1, -1):
        p, v, i = s[:3].copy(), s[3:].copy(), i0; h = sg * H
        while 0 <= i + 2 * sg < len(g) and LIM[0] < g[i] < LIM[1]:
            a1 = acc(p, i); p2 = p + h / 2 * v; v2 = v + h / 2 * a1; a2 = acc(p2, i + sg); p3 = p + h / 2 * v2; v3 = v + h / 2 * a2; a3 = acc(p3, i + sg); p4 = p + h * v3; v4 = v + h * a3; a4 = acc(p4, i + 2 * sg)
            p = p + h / 6 * (v + 2 * v2 + 2 * v3 + v4); v = v + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4); i += 2 * sg; X[i // 2] = np.r_[p, v]
    return X
from scipy.interpolate import CubicHermiteSpline as CH
def model(s):
    X = path(s); k = np.isfinite(X[:, 0]); f = CH(g[::2][k], X[k, :3], X[k, 3:]); d = 22.
    for _ in range(4): q = f(J - d / C) - O; d = np.linalg.norm(q, axis=1)
    return q / d[:, None], d
SG = 4.2 / 206264.806
def res(z): q, d = model(z * np.r_[1, 1, 1, K, K, K]); return np.r_[(q * E).sum(1), (q * N).sum(1)] / SG
def elements(s, sun):
    p, v = s[:3].copy(), s[3:].copy(); c, si = np.cos(np.radians(23.4392911)), np.sin(np.radians(23.4392911))
    if sun: p -= B['sun'][i0]; v -= (B['sun'][i0 + 2] - B['sun'][i0 - 2]) / (g[i0 + 2] - g[i0 - 2])
    Q = np.array([[1, 0, 0], [0, c, si], [0, -si, c]]); p, v = Q @ p, Q @ v; r = np.linalg.norm(p); mu = GM * (1 if sun else sum(M.values())); h = np.cross(p, v); e = np.cross(v, h) / mu - p / r; a = 1 / (2 / r - v @ v / mu); i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); O_ = np.degrees(np.arctan2(h[0], -h[1])) % 360; n = np.array([-h[1], h[0], 0]); ee = np.linalg.norm(e); w = np.degrees(np.arccos(n @ e / np.linalg.norm(n) / ee)); w = w if e[2] >= 0 else 360 - w
    return dict(a=a, e=ee, i=i, node=O_, peri=w, q=a * (1 - ee), r=r)
best = None; m = len(J) // 2
for d in (10, 15, 20, 25, 30, 40):
    dt = J[-1] - J[0]; p = O + d * u; v = (p[-1] - p[0]) / dt; s = np.r_[O[m] + d * u[m] + v * (T0 - J[m]), v]; f = least_squares(res, s / np.r_[1, 1, 1, K, K, K], x_scale='jac', max_nfev=60)
    if best is None or 2 * f.cost < 2 * best.cost: best = f
    print('start', d, 'au: chi2 %.2f' % (2 * f.cost), flush=True)
f = best; cov = np.linalg.inv(f.jac.T @ f.jac); s = f.x * np.r_[1, 1, 1, K, K, K]; print('points', len(J), 'chi2 %.2f for %d' % (2 * f.cost, 2 * len(J) - 6), 'largest miss %.1f"' % (np.abs(f.fun).max() * 4.2)); q, d = model(s); print('distance from TESS', np.round(d, 2).tolist())
D = np.random.default_rng(1).multivariate_normal(f.x, cov, 3000) * np.r_[1, 1, 1, K, K, K]
for nm, sun in (('heliocentric', True), ('centre of mass', False)):
    e = elements(s, sun); Z = [elements(z, sun) for z in D]; print(nm, 'JD %.1f' % T0, {k: [round(float(v), 3)] + np.round(np.percentile([z[k] for z in Z], [2.5, 97.5]), 3).tolist() for k, v in e.items()})
jd = np.array([2457800.5, 2458150.5, 2458556.043, 2458900.5, 2459267.483, 2459650.5, 2460001.303, 2460380.5, 2460740.5, 2461100.5, 2461398.5]); eo = ac.get_body_barycentric('earth', at.Time(jd, format='jd', scale='tdb')).xyz.to('au').value.T; ob = np.r_[eo, ephem.tess(np.array([2460732.539]))]; jj = np.r_[jd, 2460732.539]
LIM[:] = [g[0], g[-1]]
def place(z):
    X = path(z); k = np.isfinite(X[:, 0]); f = CH(g[::2][k], X[k, :3], X[k, 3:]); d = 23.
    for _ in range(4): q = f(jj - d / C) - ob; d = np.linalg.norm(q, axis=1)
    return np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 360, np.degrees(np.arcsin(q[:, 2] / d))
b0 = place(s); Z = np.array([place(z) for z in D[:40]])
for i, j in enumerate(jj): print(at.Time(j, format='jd').iso[:16], 'TESS' if i == len(jd) else 'Earth', f'RA {b0[0][i]:.4f} Dec {b0[1][i]:+.4f} +- {np.std(Z[:, 0, i]) * np.cos(np.radians(b0[1][i])) * 3600:.1f}" {np.std(Z[:, 1, i]) * 3600:.1f}"')
if os.environ.get('N_EPH'):          # daily places from the Earth, 2012 to 2026, for lists of archive images: JD, RA, Dec, 1-sigma errors in arcsec
    jj = np.arange(2456230.5, 2461410., 1.); ob = ac.get_body_barycentric('earth', at.Time(jj, format='jd', scale='tdb')).xyz.to('au').value.T; c = place(s); Z = np.array([place(z) for z in D[:16]])
    np.save(os.environ['N_EPH'], np.c_[jj, c[0], c[1], np.std(Z[:, 0], 0) * np.cos(np.radians(c[1])) * 3600, np.std(Z[:, 1], 0) * 3600])
    np.savez(os.environ['N_EPH'] + '.states.npz', jd=g[::2], X=path(s), sun=B['sun'][::2])
