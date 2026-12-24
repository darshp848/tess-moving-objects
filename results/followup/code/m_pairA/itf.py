"""MPC isolated tracklets within 20 arcsec of the ground orbit at their own time. itf.py FIT.npz ITF.gz"""
import sys, gzip, numpy as np, orb; from scipy.interpolate import CubicSpline
Z = np.load(sys.argv[1]); X, V = Z['X'][:1], Z['V'][:1]; T = np.arange(2453000.5, 2461400.5, 1.); r, d, _ = orb.seen(X, V, *orb.geo(T)); u = np.c_[np.cos(np.radians(d[0])) * np.cos(np.radians(r[0])), np.cos(np.radians(d[0])) * np.sin(np.radians(r[0])), np.sin(np.radians(d[0]))]; cs = CubicSpline(T, u); n = 0; buf = []; hit = []; dj = {}; d0, d1 = d.min() - .5, d.max() + .5; total = 0
def flush():
    global buf
    if not buf: return
    t = np.array([b[1] for b in buf]); a, b = np.radians([q[2] for q in buf]), np.radians([q[3] for q in buf]); w = np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]; c = cs(t); c /= np.linalg.norm(c, axis=1)[:, None]; s = np.degrees(np.linalg.norm(w - c, axis=1)) * 3600
    for i in np.where(s < 60)[0]: hit.append((round(float(s[i]), 1), *buf[i]))
    buf = []
for l in gzip.open(sys.argv[2], 'rt', encoding='latin1'):
    total += 1; k = l[15:25]
    try:
        dc = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56].strip() or 0) / 3600; dc = -dc if l[44] == '-' else dc
        if not d0 < dc < d1: continue
        if k not in dj: dj[k] = float((np.datetime64(k.replace(' ', '-')) - np.datetime64('2000-01-01')).astype(int) + 2451544.5)
        if not T[0] < dj[k] < T[-1]: continue
        buf.append((l[5:12], dj[k] + float('0' + l[25:32].strip()), 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600), dc, l[65:71], l[77:80], k)); n += 1
        if len(buf) > 50000: flush()
    except ValueError: pass
flush(); print('ITF lines', total, 'in the declination range and years', n, '; within 60 arcsec (seen from the centre of the Earth) at their own time:', len(hit)); [print(h) for h in sorted(hit)[:20]]
