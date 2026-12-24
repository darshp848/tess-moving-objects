"""Normal points for the orbit fit: 8 pieces per sector, shift of the sector track fitted by S/N. usage: normal.py SECTOR"""
import sys, json, pickle, numpy as np, rev
from scipy.optimize import minimize
sec = int(sys.argv[1])
d = pickle.load(open(rev.D + f'clean_s{sec}.pkl', 'rb')); r = d['r']; xb, yb = d['trk']; t = r['t']
s1 = json.load(open(f'step1_s{sec}.json')); spread = s1['spread']
tag = {11: 's0011_1_4', 37: 's0037_1_2'}[sec]
meta = json.load(open(rev.D + tag + '_meta.json'))
# BARYCORR per bin: frame values averaged per bin (interpolated over frame times)
ft = np.array([f['t'] for f in meta['frames']]); fb = np.array([f['bary'] for f in meta['frames']])
bary = np.interp(t, ft, fb)
n, ins = rev.interp(r['num'], xb, yb, r)
idx = np.where(ins)[0]; out = []
for q in np.array_split(idx, 8):
    sel = np.zeros(len(t), bool); sel[q] = True
    f = lambda u: -rev.raw_sn(r, xb + u[0], yb + u[1], sel) / spread
    o = minimize(f, [0, 0], method='Nelder-Mead', options=dict(xatol=0.005, fatol=1e-4, initial_simplex=[[0, 0], [0.5, 0], [0, 0.5]]))
    z0 = -o.fun
    if z0 < 3 or np.hypot(*o.x) > 3: out.append(dict(t=float(t[q].mean()), z=float(z0), used=False)); continue
    # errors: curvature of z^2 (second differences at +-0.4 px)
    h = 0.4; z2 = lambda u: f(u) ** 2
    cxx = (z2(o.x + [h, 0]) + z2(o.x - [h, 0]) - 2 * z0 ** 2) / h ** 2; cyy = (z2(o.x + [0, h]) + z2(o.x - [0, h]) - 2 * z0 ** 2) / h ** 2
    cxy = (z2(o.x + [h, h]) + z2(o.x - [h, h]) - z2(o.x + [h, -h]) - z2(o.x + [-h, h])) / (4 * h ** 2)
    H = -0.5 * np.array([[cxx, cxy], [cxy, cyy]])  # chi2 = -z^2 ; half Hessian of chi2... chi2 ~ const + u^T H2 u with H2 = -(1/2) d2(z2)
    try: C = np.linalg.inv(H)
    except Exception: C = np.eye(2)
    ex = float(np.sqrt(max(C[0, 0], 0.01) + 0.15 ** 2)); ey = float(np.sqrt(max(C[1, 1], 0.01) + 0.15 ** 2))
    # weighted mean time of the piece (weights = den along the track)
    dn, _ = rev.interp(r['den'], xb, yb, r); w = dn[q]; tm = float((t[q] * w).sum() / w.sum())
    xm = float(np.interp(tm, t, xb) + o.x[0]); ym = float(np.interp(tm, t, yb) + o.x[1])
    ra, de = r['wcs'].all_pix2world([[xm, ym]], 0)[0]
    # local Jacobian d(ra*cos, dec)/d(x, y) in arcsec per px
    p1 = r['wcs'].all_pix2world([[xm + 1, ym], [xm, ym + 1]], 0)
    Jm = np.array([[(p1[0][0] - ra) * np.cos(np.radians(de)) * 3600, (p1[1][0] - ra) * np.cos(np.radians(de)) * 3600], [(p1[0][1] - de) * 3600, (p1[1][1] - de) * 3600]])
    out.append(dict(t=tm, t_sc=tm - float(np.interp(tm, t, bary)), z=float(z0), dx=float(o.x[0]), dy=float(o.x[1]), ex=ex, ey=ey, x=xm, y=ym, ra=float(ra), dec=float(de), J=Jm.tolist(), used=True))
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[-1].items() if k != 'J'}, flush=True)
json.dump(out, open(f'normal_s{sec}.json', 'w'), indent=1)
