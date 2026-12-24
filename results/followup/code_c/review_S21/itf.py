"""Step 4b: every line of the MPC isolated-tracklet file within 30 arcsec of the reviewer's orbit (geocentric place, daily table, 2010-2026)."""
import gzip, json, numpy as np, eph
from astropy.time import Time
A = json.load(open('/home/user/work/fu_review2/orbit_all.json')); o = eph.Orbit(np.array(A['state']), A['epoch'], 2455190., 2461420.)
t = np.arange(2455200., 2461400., 1.0); P = np.array([eph.place_from(o, x, eph.earth(x))[:2] for x in t])
y0 = {y: Time(f'{y}-01-01', scale='utc').jd for y in range(2010, 2028)}; cum = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
n = 0; pre = 0; hits = []
for l in gzip.open('/home/user/work/kd/mpc/itf.txt.gz', 'rt', errors='replace'):
    n += 1
    if len(l) < 56 or l[14] not in 'CSAcsBVX ' or l[44] != '+': continue
    try:
        y = int(l[15:19])
        if y < 2010: continue
        dd = int(l[45:47])
        if not 26 <= dd <= 44: continue
        rh = int(l[32:34])
        if not 8 <= rh <= 12: continue
        m = int(l[20:22]); d = float(l[23:32]); jd = y0[y] + cum[m - 1] + (1 if (y % 4 == 0 and m > 2) else 0) + d - 1
        ra = (rh + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = dd + int(l[48:50]) / 60 + float(l[51:56]) / 3600
    except ValueError: continue
    pre += 1; pr = np.interp(jd, t, P[:, 0]); pd = np.interp(jd, t, P[:, 1]); s = np.hypot((ra - pr) * np.cos(np.radians(de)), de - pd) * 3600
    if s < 30: hits.append((l[:80].rstrip(), round(float(s), 2)))
out = dict(lines=n, lines_in_box=pre, note='geocentric place, so up to 0.3 arcsec of parallax is not removed', within_30_arcsec=hits)
json.dump(out, open('/home/user/work/fu_review2/itf.json', 'w'), indent=1); print(json.dumps(out, indent=0)[:3000])
