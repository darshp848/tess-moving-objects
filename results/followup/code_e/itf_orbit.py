"""itf_orbit.py PEAK obs.json YYYYMM0 YYYYMM1 [maxsd arcsec] : MPC unlinked tracklets on the fitted orbit (geocentre; parallax allowed for by 1.5 arcsec + distance)."""
import sys, json, gzip, numpy as np, nbody
from astropy.time import Time
from search import known
k, o, a, b = sys.argv[1:5]; f = nbody.nfit(k, json.load(open(o))); lo, hi = Time(f'{a[:4]}-{a[4:]}-01').mjd, Time(f'{b[:4]}-{b[4:]}-28').mjd
G = np.arange(lo - 2, hi + 4, 2.); geo = lambda jd: known.eph()[0, 3].compute(jd) / known.AU + known.eph()[3, 399].compute(jd) / known.AU
P = nbody.where(f, G, 150, geo)[0]; U = np.array([known.sky2unit(p[0], p[1]) for p in P]); W = []; d0 = {}          # t, 3, n
par = 8.8 / np.median(f['el']['r'] - 1.); Q = {}
with gzip.open('/root/work/kd/mpc/itf.txt.gz', 'rt', encoding='latin1') as fh:
    for l in fh:
        ym = l[15:19] + l[20:22]
        if not a <= ym <= b or l[14] in 'sRrvXx': continue
        try:
            y = l[15:25]
            if y not in d0: d0[y] = Time(y.replace(' ', '-')).mjd
            t = d0[y] + float('0' + l[25:32].strip()); r = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); d = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600; d = -d if l[44] == '-' else d
        except ValueError: continue
        W.append((t, r, d, l[5:12].strip() + ' ' + l[77:80], l[65:71].strip()))
print('observations', len(W)); T = np.array([w[0] for w in W]); u = known.sky2unit(np.array([w[1] for w in W]), np.array([w[2] for w in W])).T; i = np.clip(np.searchsorted(G, T) - 1, 0, len(G) - 2); s = (T - G[i]) / 2; m0 = U[:, :, 0]; m = m0[i] * (1 - s)[:, None] + m0[i + 1] * s[:, None]; m /= np.linalg.norm(m, axis=1)[:, None]; sep = np.degrees(np.arccos(np.clip((u * m).sum(1), -1, 1)))
sd = np.array([np.degrees(np.arccos(np.clip((U[j, :, 1:].T @ U[j, :, 0]), -1, 1))).std() + np.degrees(np.arccos(np.clip((U[j, :, 1:].T @ U[j, :, 0]), -1, 1))).mean() for j in range(len(G))]); c = np.flatnonzero(sep < np.minimum(2.5 * sd[i] + 20 / 3600, 3.)); g = {}
for j in c: g.setdefault(W[j][3] + ' %d' % T[j], []).append(j)
print('tracklets near the orbit', len(g)); n = 0
for key, J in g.items():
    if len(J) < 2: continue
    J = sorted(J, key=lambda j: T[j]); x, y = J[0], J[-1]; dt = T[y] - T[x]
    if dt < .005 or dt > 1: continue
    j = i[x]; cd = np.cos(np.radians(W[x][2])); v = np.array([(W[y][1] - W[x][1]) * cd, W[y][2] - W[x][2]]) * 3600 / dt / 24; q = [known.unit2sky(z[:, None]) for z in (m[x], m[y])]; vm = np.array([(q[1][0][0] - q[0][0][0]) * cd, q[1][1][0] - q[0][1][0]]) * 3600 / dt / 24
    if np.hypot(*(v - vm)) > max(1.5, .15 * np.hypot(*vm), .5 / dt / 24 * 1.4) : continue
    tr = known.sky2unit(P[j][0] * (1 - s[x]) + P[j + 1][0] * s[x], P[j][1] * (1 - s[x]) + P[j + 1][1] * s[x]); dr = np.array([(P[j][0] * (1 - s[x]) + P[j + 1][0] * s[x] - W[x][1]) * cd, P[j][1] * (1 - s[x]) + P[j + 1][1] * s[x] - W[x][2]]) * 3600; C = np.cov(dr) + (1 + par**2) * np.eye(2); z = dr[:, 0]; n += 1
    print(key, 'n', len(J), 'mag', [W[h][4] for h in J], 'sep %.0f arcsec, chi2 %.1f, rate %.2f %.2f orbit %.2f %.2f, sd %.0f' % (sep[x] * 3600, z @ np.linalg.solve(C, z), *v, *vm, sd[j] * 3600), 'RA %.5f Dec %.5f MJD %.5f' % (W[x][1], W[x][2], T[x]))
print('with a matching rate', n)
