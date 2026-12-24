"""Test of vs38_rule.md. JPL places of 2025 VS38 are taken as seen from TESS (500@-95) instead of the Earth's centre, so that worker C's
link.py can use them unchanged; inside JPL's own arc this makes no difference to the test."""
import sys; sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import numpy as np, requests, json, third
from lite import link, ephem
DES = sys.argv[1] if len(sys.argv) > 1 else '2025 VS38'; DATES = sys.argv[2].split(',') if len(sys.argv) > 2 else ['2025-11-15', '2025-11-20', '2025-11-26']
L = [('s0002_1_1', 'slow', 430, 932), ('s0029_1_1', 'slow', 539, 989), ('s0069_1_1', 'slow', 1719.6, 1410.6)]
P = dict(format='json', COMMAND=f"'DES={DES};'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@-95'", TLIST=' '.join(f"'{d}'" for d in DATES), QUANTITIES="'1,9,20'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", CSV_FORMAT="'YES'", OBJ_DATA="'NO'", CAL_FORMAT="'JD'")
x = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=P, timeout=40).json()['result']
if '$$SOE' not in x: print(x[-600:]); raise SystemExit
R = [l.split(',') for l in x.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]; J = np.array([[float(r[0]) + 69.2 / 86400, float(r[3]), float(r[4])] for r in R]); print('JPL', DES, J.round(5).tolist(), 'V', R[1][5], 'TESS table ends', ephem._te[-1, 0])
t = [third.track(*a) for a in L]; q, D, C = third.cloud(t, n=200); o = ephem.tess(J[:, 0]); U = np.array([link.model(p, D.F, D.o0, D.t0, J[:, 0], o, link.PT[0], link.PP, link.MASS) for p in C])
f = link.frame_at(J[1, 1], J[1, 2]); Y = link.plane(U[:, 1], f) * link.AS; m = np.median(Y, 0); w, v = np.linalg.eigh(np.cov((Y - m).T)); s = np.sqrt(w); d = v.T @ (-m)
print('cloud on the middle date: centre off by (E, N) arcsec', (-m).round(1).tolist(), '| sigma along, across', s[::-1].round(1).tolist(), '| offset along, across', d[::-1].round(1).tolist(), '| in sigma', (d / s)[::-1].round(2).tolist()); ok1 = abs(d[1]) < 3 * s[1] and abs(d[0]) < max(3 * s[0], 15); print('(1)', ok1)
F = link.fit(t + [dict(id=DES, sector=999, points=[[*j, 3.0] for j in J])]); print('(2)', link.verdict(F), {k: round(float(F[k]), 4) for k in ('chi2', 'dof', 'prob', 'r', 'a', 'e', 'i', 'q', 'sigma_r')})
# (3) all distant objects of JPL, two-body from their epoch to the middle date
B = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'pdes,epoch,e,a,i,om,w,ma', 'sb-class': 'TNO,CEN', 'full-prec': 'true'}, timeout=90).json()['data']; B = [r for r in B if None not in r]; E = np.array([[float(z) for z in r[1:]] for r in B]); g = (E[:, 1] < .999) & (E[:, 2] > 0); E = E[g]; N = [r[0] for r, k in zip(B, g) if k]
k = np.sqrt(link.GM); T = J[1, 0]; k0 = int(round(T - link.PT[0])); sun = link.PP[k0, 0]; ep, e, a, i, om, w_, ma = E.T; i, om, w_, ma = map(np.radians, (i, om, w_, ma)); M = ma + k * a**-1.5 * (T - 35 / 173.14 - ep); X = M + e * np.sin(M)
for _ in range(50): X = X - (X - e * np.sin(X) - M) / (1 - e * np.cos(X))
xv = a * (np.cos(X) - e); yv = a * np.sqrt(1 - e * e) * np.sin(X); cw, sw, co, so, ci, si = np.cos(w_), np.sin(w_), np.cos(om), np.sin(om), np.cos(i), np.sin(i)
H = np.stack([(co * cw - so * sw * ci) * xv + (-co * sw - so * cw * ci) * yv, (so * cw + co * sw * ci) * xv + (-so * sw + co * cw * ci) * yv, sw * si * xv + cw * si * yv]); eps = np.radians(23.4392911); H = np.stack([H[0], np.cos(eps) * H[1] - np.sin(eps) * H[2], np.sin(eps) * H[1] + np.cos(eps) * H[2]])
u = H.T + sun - o[1]; u /= np.linalg.norm(u, axis=1)[:, None]; Z = (link.plane(u, f) * link.AS - m) @ v; near = (abs(Z[:, 1]) < 3 * s[1]) & (abs(Z[:, 0]) < max(3 * s[0], 15)) & (u @ f[2] > .9); print('(3)', len(N), 'JPL distant objects; inside the same region:', [N[j] for j in np.where(near)[0]], '| within 1 deg:', int((np.hypot(*(link.plane(u, f) * link.AS).T) < 3600)[u @ f[2] > .9].sum()))
