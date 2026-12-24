"""p4: how often would a shifted orbit pick up unlinked tracklets as close as P111Q4l and P103bVE? All tracklets within 4 deg of the orbit, 2012 to 2025.
Orbit for the test: two sectors + June 10 (p4three). For each shift (0.4 to 3 deg, 400 directions, the same for all dates) count tracklets that pass the search rule."""
import sys, json, gzip, pickle, numpy as np, nbody
sys.path.insert(0, '/root/work/fu13'); import p4w
from astropy.time import Time
from search import known
f = p4w.orb('p4three'); G = np.arange(Time('2012-01-01').mjd, Time('2025-12-31').mjd, 2.); geo = lambda jd: known.eph()[0, 3].compute(jd) / known.AU + known.eph()[3, 399].compute(jd) / known.AU
P = nbody.where(f, G, 60, geo)[0]; m0 = np.array([known.sky2unit(p[0][0], p[1][0]) for p in P]); cv = []
for r, d in P: x = np.array([(r - r[0]) * np.cos(np.radians(d[0])), d - d[0]]) * 3600; cv.append(np.cov(x))
cv = np.array(cv); d0 = {}; g = {}
for l in gzip.open('/root/work/kd/mpc/itf.txt.gz', 'rt', encoding='latin1'):
    if not '2012' <= l[15:19] <= '2025' or l[14] in 'sRrvXx': continue
    try:
        y = l[15:25]
        if y not in d0: d0[y] = Time(y.replace(' ', '-')).mjd
        t = d0[y] + float('0' + l[25:32].strip()); k = int((t - G[0]) // 2)
        if not 0 <= k < len(G) - 1: continue
        d = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600; d = -d if l[44] == '-' else d
        if abs(d - P[k][1][0]) > 4.5: continue
        r = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600)
    except ValueError: continue
    s = (t - G[0]) / 2 - k; m = m0[k] * (1 - s) + m0[k + 1] * s; ra, de = np.degrees(np.arctan2(m[1], m[0])) % 360, np.degrees(np.arcsin(m[2] / np.linalg.norm(m))); x = ((r - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600; z = (d - de) * 3600
    if np.hypot(x, z) < 4 * 3600: g.setdefault((l[5:12], l[77:80], int(t)), []).append((t, x, z, k, *((m0[k + 1] - m0[k]) / 2 * 206264.8 / 24)))
A = []
for key, L in g.items():
    L.sort(); a, b = L[0], L[-1]; dt = (b[0] - a[0]) * 24
    if dt < .12 or dt > 24: continue
    v = np.linalg.norm(a[4:7]); dv = np.hypot(b[1] - a[1], b[2] - a[2]) / dt
    if dv <= max(1.5, .15 * v, .7 / dt): A.append((a[1], a[2], a[3], key))
print('tracklets within 4 deg', len(g), 'with the rate of the orbit', len(A)); X = np.array([a[:2] for a in A]); K = np.array([a[2] for a in A]); iv = np.array([np.linalg.inv(cv[k] + 9 * np.eye(2)) for k in K])
def count(s): d = X - s; return np.einsum('ni,nij,nj->n', d, iv, d) < 9.2
print('unshifted', [A[i][3] for i in np.flatnonzero(count(np.zeros(2)))]); rng = np.random.default_rng(3); C = []; yr = np.array([G[k] for k in K])
for _ in range(1000): r, a = rng.uniform(.4, 3) * 3600, rng.uniform(0, 2 * np.pi); c = count(np.array([r * np.cos(a), r * np.sin(a)])); C.append((c.sum(), (c & (abs(yr - 59021) < 200)).sum()))
C = np.array(C); print('shifted: mean number %.3f, share with 1 or more %.3f, 2 or more %.4f; within 200 d of June 2020: mean %.4f' % (C[:, 0].mean(), (C[:, 0] > 0).mean(), (C[:, 0] > 1).mean(), C[:, 1].mean()))
