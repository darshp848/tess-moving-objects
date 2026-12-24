"""Each linked orbit against every distant MPC object at the date on which that object was last observed, when its listed place is good even for a
short arc. Two-body places from the MPC orbit file (today's file of search/known.py). Prints objects within 1.5 deg, best first."""
import gzip, json, sys, numpy as np, lite, third, export_list
from lite import link, ephem, known
from pathlib import Path
f = next(p for p in sorted(known.CACHE.glob('MPCORB*')) if p.suffix in ('.gz', '.DAT', '.dat')); op = gzip.open if f.suffix == '.gz' else open; dg = lambda c: int(c) if c.isdigit() else ord(c) - 55; O = []
from astropy.time import Time
jd = lambda y, m, d: 367 * y - 7 * (y + (m + 9) // 12) // 4 + 275 * m // 9 + d + 1721013.5
with op(f, 'rt', errors='replace') as fh:
    for l in fh:
        if len(l) < 202 or not l[92:103].strip(): continue
        try: a = float(l[92:103]); e = float(l[70:79])
        except ValueError: continue
        if a < 5.4 or a * (1 + e) < 8: continue
        try: E = l[20:25]; ep = jd(100 * dg(E[0]) + int(E[1:3]), dg(E[3]), dg(E[4])); D = l[194:202]; lo = jd(int(D[:4]), int(D[4:6]), int(D[6:8])); O.append((l[166:194].strip(), a, e, *[np.radians(float(l[p:q])) for p, q in ((59, 68), (48, 57), (37, 46), (26, 35))], ep, lo, l[127:136].strip(), l[105:106], l[8:13].strip()))
        except ValueError: continue
print(f.name, len(O), 'objects'); A = np.array([o[1:9] for o in O], float); keep = (A[:, 7] > link.PT[0] + 70) & (A[:, 7] < link.PT[-1] - 70); O = [o for o, k in zip(O, keep) if k]; A = A[keep]; print(len(O), 'last seen between 2018 and 2026')
a, e, i, om, w, M, ep, lo = A.T; k = np.sqrt(link.GM); M = M + k * a**-1.5 * (lo - ep); Ec = M.copy()
for _ in range(60): Ec = Ec - (Ec - e * np.sin(Ec) - M) / (1 - e * np.cos(Ec))
P = np.stack([a * (np.cos(Ec) - e), a * np.sqrt(1 - e * e) * np.sin(Ec)]); cw, sw, co, so, ci, si = np.cos(w), np.sin(w), np.cos(om), np.sin(om), np.cos(i), np.sin(i)
X = np.stack([(cw * co - sw * so * ci) * P[0] + (-sw * co - cw * so * ci) * P[1], (cw * so + sw * co * ci) * P[0] + (-sw * so + cw * co * ci) * P[1], sw * si * P[0] + cw * si * P[1]], 1); c, s = np.cos(known.EPS), np.sin(known.EPS); X = np.stack([X[:, 0], c * X[:, 1] - s * X[:, 2], s * X[:, 1] + c * X[:, 2]], 1)
E = ephem.earth(lo); S = link.PP[np.round(lo - link.PT[0]).astype(int), 0]; G = X + S - E; dist = np.linalg.norm(G, axis=1); U = G / dist[:, None]; order = np.argsort(lo)
for n, T in export_list.O.items():
    q, D, C = third.cloud([third.track(*t) for t in T], 60); V = np.array([link.model(p, D.F, D.o0, D.t0, lo[order], E[order], link.PT[0], link.PP, link.MASS) for p in C]); d = np.degrees(np.arccos(np.clip((V[0] * U[order]).sum(1), -1, 1))); r = []
    for j in np.where(d < 1.5)[0]:
        f_ = link.frame_at(np.degrees(np.arctan2(V[0, j, 1], V[0, j, 0])), np.degrees(np.arcsin(V[0, j, 2]))); y = np.stack([V[1:, j] @ f_[0], V[1:, j] @ f_[1]], 1) * link.AS; m = order[j]; z = np.array([U[m] @ f_[0], U[m] @ f_[1]]) / (U[m] @ f_[2]) * link.AS; cv = np.cov(y.T) + np.eye(2) * 60.**2; r.append((float(z @ np.linalg.solve(cv, z)), d[j], m))
    r.sort(); print(f'== {n}: {len(r)} within 1.5 deg'); [print('  ', O[m][0], 'last seen', Time(lo[m], format='jd').isot[:10], 'arc', O[m][9], 'U', O[m][10], 'H', O[m][11], '| off %.1f arcmin, chi2 %.1f (with 1 arcmin added)' % (dd * 60, cc), '| listed a %.1f e %.2f i %.1f, dist %.1f au' % (O[m][1], O[m][2], np.degrees(O[m][3]), dist[m])) for cc, dd, m in r[:5]]
