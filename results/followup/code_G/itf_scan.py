"""Session G: MPC isolated tracklet file (unlinked observations, all years) against the path of our orbit.
itf_scan.py itf.txt.gz FIT.json RA_H_LO RA_H_HI DEC_LO DEC_HI : positions in that box are compared with the orbit's place at their time (Earth's centre, daily interpolation).
Prints those within 60 arcsec and the nearest ones."""
import sys, gzip, json, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../code_F')); import nb
from astropy.time import Time
F = json.load(open(sys.argv[2])); h0, h1, d0, d1 = map(float, sys.argv[3:7]); T, RA, DE, ID = [], [], [], []; n = 0
for l in gzip.open(sys.argv[1], 'rt', errors='replace'):
    n += 1
    if len(l) < 80: continue
    try:
        hh = int(l[32:34]); dd = int(l[45:47]) * (-1 if l[44] == '-' else 1)
        if not (h0 <= hh <= h1 and d0 <= dd <= d1): continue
        y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32]); ra = (hh + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (abs(dd) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
    except ValueError: continue
    if y < 2005: continue
    T.append((y, m, d)); RA.append(ra); DE.append(de); ID.append(l[:12].strip() + ' ' + l[77:80])
tm = np.array([Time(f'{y}-{m:02d}-01', scale='utc').mjd + d - 1 for y, m, d in T]) if T else np.zeros(0); RA, DE = np.array(RA), np.array(DE); print('lines %d, in the box since 2005: %d' % (n, len(tm)))
y = np.array(F['state']); ep = F['epoch_mjd_tdb']; g = np.linspace(53300, 61500, 8201); f = nb.integrate(y[:3], y[3:], ep, g, rtol=1e-10); a, d, _ = nb.observe(f, g, nb.earth(g)); ai = np.degrees(np.interp(tm, g, np.unwrap(np.radians(a)))) % 360; di = np.interp(tm, g, d)
s = np.hypot(((RA - ai + 180) % 360 - 180) * np.cos(np.radians(DE)), DE - di) * 3600; k = np.argsort(s)
for j in k[:8]: print('   %.0f"  MJD %.3f RA %.5f Dec %.5f  %s' % (s[j], tm[j], RA[j], DE[j], ID[j]))
print('   within 60": %d, within 600": %d' % ((s < 60).sum(), (s < 600).sum()))
