"""Own scan of the raw Isolated Tracklet File along orbit B (geocentric place, daily table, cubic interpolation)."""
import gzip, numpy as np, json, orb
from scipy.interpolate import CubicSpline
from astropy.time import Time
B = json.load(open('orbitB.json')); st = np.array(B['state']); t0 = B['epoch_jd_tdb']
T1, T2 = 2454800., 2461500.
import fit; fit.T1, fit.T2 = T1, T2
f = orb.integrate(st, t0, T1, T2); tg = np.arange(T1 + 5, T2 - 5, 1.0); ra, de, rho = orb.radec(f, tg, '500')
u = np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]); cs = CubicSpline(tg, u.T)
cum = np.array([0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334])
out = []; n = 0
jd0 = {y: Time(f'{y}-01-01', scale='utc').jd for y in range(1990, 2028)}
buf = []
with gzip.open('/home/user/itf/itf.txt.gz', 'rt', encoding='latin1') as h:
    for L in h:
        if len(L) < 80: continue
        try:
            y = int(L[15:19])
            if y < 2009: continue
            m = int(L[20:22]); d = float(L[23:32]); jd = jd0[y] + cum[m - 1] + (1 if (m > 2 and y % 4 == 0) else 0) + d - 1
            a = 15 * (int(L[32:34]) + int(L[35:37]) / 60 + float(L[38:44]) / 3600); dd = (int(L[45:47]) + int(L[48:50]) / 60 + float(L[51:56]) / 3600) * (-1 if L[44] == '-' else 1)
        except ValueError: continue
        buf.append((jd, a, dd, L[5:12], L[77:80], L[65:70].strip(), L[70]))
        n += 1
print(n, 'observations 2009+', flush=True)
jd = np.array([b[0] for b in buf]); a = np.radians([b[1] for b in buf]); d = np.radians([b[2] for b in buf])
ok = (jd > tg[0]) & (jd < tg[-1]); p = cs(np.clip(jd, tg[0], tg[-1])); p /= np.linalg.norm(p, axis=1)[:, None]
v = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]).T; sep = np.degrees(np.arccos(np.clip((p * v).sum(1), -1, 1))) * 3600
k = np.where(ok & (sep < 600))[0]
print('within 600 arcsec:', len(k), ' within 60:', int((sep[k] < 60).sum()), ' within 10:', int((sep[k] < 10).sum()))
res = []
for j in k[np.argsort(sep[k])][:40]:
    b = buf[j]; r, dc, _ = orb.radec(f, [b[0]], b[4] if b[4] in orb.SITES else '500')
    res.append(dict(trk=b[3], site=b[4], jd=b[0], utc=Time(b[0], format='jd').iso[:19], sep=float(sep[j]), dE=float((b[1] - r[0]) * np.cos(np.radians(b[2])) * 3600), dN=float((b[2] - dc[0]) * 3600), mag=b[5], band=b[6]))
    print(res[-1])
json.dump(res, open('itf_scan.json', 'w'))
# how many unlinked observations lie within 1 degree of the track at their own time: chance rate
k1 = ok & (sep < 3600); print('within 1 deg at own time:', int(k1.sum()), '-> expected by chance within 3 arcsec:', k1.sum() * (3 / 3600)**2)
