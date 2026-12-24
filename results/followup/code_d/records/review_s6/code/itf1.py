import gzip, numpy as np, sys
T = np.load('/home/user/data/fu/review_s6/misc/table.npz'); mj = T['mjd']; RD = T['radec']; lam = T['lam']; mid = len(lam) // 2
from astropy.time import Time
import datetime
cum = {}
def mjd(y, m, d):
    k = (y, m)
    if k not in cum: cum[k] = (datetime.date(y, m, 1) - datetime.date(1858, 11, 17)).days
    return cum[k] + d - 1
near = []; n = 0
for l in gzip.open('/home/user/data/mpc/itf.txt.gz', 'rt', errors='replace'):
    n += 1
    if len(l) < 56 or l[14] in 'sSvVrR': continue
    try:
        t = mjd(int(l[15:19]), int(l[20:22]), float(l[23:32])); 
        if t < mj[0] or t > mj[-1]: continue
        ra = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); de = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
    except Exception: continue
    i = int(t - mj[0]); f = t - mj[0] - i; c = RD[mid, i] * (1 - f) + RD[mid, i + 1] * f
    if abs(de - c[1]) < .25 and abs((ra - c[0]) * np.cos(np.radians(de))) < .25: near.append((t, ra, de, l.rstrip('\n')))
print('ITF lines', n, 'within 0.25 deg box of the middle orbit', len(near))
res = []
for t, ra, de, l in near:
    i = int(t - mj[0]); f = t - mj[0] - i; P = RD[:, i] * (1 - f) + RD[:, i + 1] * f; cd = np.cos(np.radians(de)); E = (P[:, 0] - ra) * cd * 3600; N = (P[:, 1] - de) * 3600
    # fine interpolation along the family
    x = np.linspace(0, len(lam) - 1, 4000); Ei = np.interp(x, np.arange(len(lam)), E); Ni = np.interp(x, np.arange(len(lam)), N); d = np.hypot(Ei, Ni); k = d.argmin(); res.append((d[k], np.interp(x[k], np.arange(len(lam)), lam), t, l))
res.sort(key=lambda r: r[0])
import collections; tr = collections.defaultdict(list)
for d, lm, t, l in res:
    if d < 30: tr[l[:12].strip()].append((round(d, 1), round(float(lm), 2), l[15:32], l[65:71], l[77:80]))
for k, v in tr.items(): print(k, len(v), v[:6])
