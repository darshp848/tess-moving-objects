"""Session G: chance rate for an isolated tracklet matching an orbit's path. itf_chance.py itf.txt.gz FIT.json RA_H_LO RA_H_HI DEC_LO DEC_HI
A match = a tracklet (same MPC tracklet name, same night, two or more positions) within DIST arcsec of the orbit's place at its time, with a motion within 1.5 arcsec/h of the orbit's in E and in N.
Counted for the real path and for 200 paths shifted by 0.3 to 3 deg in RA and Dec."""
import sys, gzip, json, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../code_F')); import nb
from astropy.time import Time
F = json.load(open(sys.argv[2])); h0, h1, d0, d1 = map(float, sys.argv[3:7]); DIST = 600.; G = {}
for l in gzip.open(sys.argv[1], 'rt', errors='replace'):
    if len(l) < 80: continue
    try:
        hh = int(l[32:34]); dd = int(l[45:47]) * (-1 if l[44] == '-' else 1)
        if not (h0 <= hh <= h1 and d0 <= dd <= d1): continue
        y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32]); ra = (hh + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (abs(dd) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
    except ValueError: continue
    if y < 2010: continue
    G.setdefault((l[:12].strip(), l[77:80], y, m, int(d)), []).append((y, m, d, ra, de))
T = []
for k, v in G.items():
    if len(v) < 2: continue
    v.sort(key=lambda q: q[2]); t = [Time(f'{q[0]}-{q[1]:02d}-01', scale='utc').mjd + q[2] - 1 for q in v]; dt = (t[-1] - t[0]) * 24
    if dt < .1: continue
    cd = np.cos(np.radians(v[0][4])); T.append((k[0], np.mean(t), np.mean([q[3] for q in v]), np.mean([q[4] for q in v]), (v[-1][3] - v[0][3]) * cd * 3600 / dt, (v[-1][4] - v[0][4]) * 3600 / dt))
print('tracklets with two or more positions in the box since 2010:', len(T)); nm = [q[0] for q in T]; tm, RA, DE, vE, vN = (np.array([q[i] for q in T]) for i in range(1, 6))
y = np.array(F['state']); ep = F['epoch_mjd_tdb']; g = np.linspace(55190, 61500, 6311); f = nb.integrate(y[:3], y[3:], ep, g, rtol=1e-10); a, d, _ = nb.observe(f, g, nb.earth(g)); au = np.unwrap(np.radians(a))
ai = np.degrees(np.interp(tm, g, au)); di = np.interp(tm, g, d); a2 = np.degrees(np.interp(tm + .04, g, au)); d2 = np.interp(tm + .04, g, d); pE = (a2 - ai) * np.cos(np.radians(di)) * 3600 / .96; pN = (d2 - di) * 3600 / .96
def count(sa, sd):
    s = np.hypot(((RA - (ai + sa) + 180) % 360 - 180) * np.cos(np.radians(DE)), DE - (di + sd)) * 3600; m = (s < DIST) & (abs(vE - pE) < 1.5) & (abs(vN - pN) < 1.5); return m
m = count(0, 0); print('real path: matches', int(m.sum()), [(nm[i], round(float(tm[i]), 2), round(float(vE[i]), 2), round(float(vN[i]), 2), 'predicted', round(float(pE[i]), 2), round(float(pN[i]), 2)) for i in np.flatnonzero(m)])
slow = (abs(vE - pE) < 1.5) & (abs(vN - pN) < 1.5); print('tracklets anywhere in the box whose motion matches the orbit at their date:', int(slow.sum()), 'of', len(T))
rng = np.random.default_rng(1); c = [int(count(rng.choice([-1, 1]) * rng.uniform(.3, 3) / np.cos(np.radians(30)), rng.choice([-1, 1]) * rng.uniform(.3, 3)).sum()) for _ in range(200)]; print('200 shifted paths: matches in total %d (mean %.3f per path), paths with any %d' % (sum(c), np.mean(c), sum(x > 0 for x in c)))
