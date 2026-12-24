"""Reviewer 2: every line of the MPC isolated tracklet file near my own orbit's path (geocentric ephemeris, daily grid, cubic interpolation).
Usage: rev2_itf.py rev2_orbit.json FIT.json itf.txt.gz"""
import sys, json, gzip, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_G'); import rev2_orbit as O
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
s = np.array(json.load(open(sys.argv[1]))['all']['state']); t0 = json.load(open(sys.argv[2]))['epoch_mjd_tdb']
ts = np.arange(55197., 61400., 2.)  # 2010 to 2026
P = []
for sgn, end in ((-1, ts[0] - 1), (1, ts[-1] + 1)):
    f = solve_ivp(O.rhs, (t0, end), s, method='DOP853', rtol=1e-10, atol=1e-12, dense_output=True).sol
    for t in ts[(ts - t0) * sgn > 0]:
        jd = t + 2400000.5; e = (O.K[0, 3].compute(jd) + O.K[3, 399].compute(jd)) / O.AU; lt = 0
        for _ in range(3): d = f(t - lt)[:3] - e; lt = np.linalg.norm(d) / O.C
        P.append((t, *(d / np.linalg.norm(d)), np.linalg.norm(d)))
P = np.array(sorted(P)); cs = CubicSpline(P[:, 0], P[:, 1:4])
n = 0; hits = []
def yd(y, m, d):
    a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3; return int(d) + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045 - 2400001 + (d - int(d))
for L in gzip.open(sys.argv[3], 'rt', errors='replace'):
    if len(L) < 80 or L[14] in 'sSvVrR': continue
    try:
        y = int(L[15:19]); 
        if y < 2010: continue
        t = yd(y, int(L[20:22]), float(L[23:32])); ra = 15 * (int(L[32:34]) + int(L[35:37]) / 60 + float(L[38:44]) / 3600); de = (int(L[45:47]) + int(L[48:50]) / 60 + float(L[51:56]) / 3600) * (-1 if L[44] == '-' else 1)
    except Exception: continue
    n += 1
    if not (ts[0] < t < ts[-1]): continue
    u = cs(t + 69.2 / 86400); a = np.radians(ra); d = np.radians(de); v = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    sep = np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u), -1, 1))) * 3600
    if sep < 30: hits.append((sep, L.rstrip()))
print('lines since 2010 read', n)
for h in sorted(hits): print('%.2f arcsec  %s' % h)
