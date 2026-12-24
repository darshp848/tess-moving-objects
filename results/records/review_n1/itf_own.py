"""Reviewer, step 4c. MPC isolated tracklet file against the N1 path of two orbits in one pass:
the helper's orbit4 (tolerance 60 arcsec) and my orbit B without ZTF (tolerance 3 sigma of B along its track + 30 arcsec).
Both paths come from my integrator, geocentre, 2000 to 2026. itf_own.py O0.pkl DE440s.bsp ITF.gz"""
import sys, gzip, json, numpy as np
import own_orbit as oo
from scipy.interpolate import CubicSpline
K = oo.K; AU = oo.AU; lo, hi = 2451544.5, 2461400.5; T = np.arange(lo, hi, 2.0)
def path(x):
    P = oo.orbit(x, lo - 5, hi + 5); U = []
    for t in T:
        g = (K[0, 3].compute(t) + K[3, 399].compute(t)) / AU; d = np.linalg.norm(P(t) - g); D = P(t - d / oo.CL) - g; U.append(D / np.linalg.norm(D))
    return np.array(U)
x4 = np.array(json.load(open('/home/user/tess-moving-objects/results/followup/n1_orbit4.json'))['bary_icrf_state_au_auday']); xB = np.array(json.load(open('own_orbit.json'))['B']['state'])
U4, UB = path(x4), path(xB); gap = np.degrees(np.linalg.norm(U4 - UB, axis=1)) * 3600; c4, cB, cg = CubicSpline(T, U4), CubicSpline(T, UB), CubicSpline(T, gap)
print('orbit4 minus orbit B along the path: largest %.0f arcsec (at JD %.0f); in 2009-2023 at most %.0f arcsec' % (gap.max(), T[gap.argmax()], gap[(T > 2455000) & (T < 2460000)].max()))
dec = np.degrees(np.arcsin(U4[:, 2])); d0, d1 = dec.min() - 0.5, dec.max() + 0.5; n = nall = 0; buf = []; hit4 = []; hitB = []; dj = {}; last = ''
def flush():
    global buf
    if not buf: return
    t = np.array([b[0] for b in buf]); r = np.radians([b[1] for b in buf]); d = np.radians([b[2] for b in buf]); u_ = np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
    for cs, H, tol in ((c4, hit4, np.full(len(t), 60.)), (cB, hitB, 1.6 * np.abs(cg(t)) + 30)):      # orbit4 lies 1.2 to 1.9 sigma of B from B, so 1.6 x gap is about 3 sigma
        q = cs(t); q /= np.linalg.norm(q, axis=1)[:, None]; s = np.degrees(np.linalg.norm(u_ - q, axis=1)) * 3600
        for i in np.where(s < tol)[0]: H.append((round(float(s[i]), 1), buf[i][3]))
    buf = []
for l in gzip.open(sys.argv[3], 'rt', encoding='latin1'):
    nall += 1; k = l[15:25]
    try:
        if k not in dj: dj[k] = (np.datetime64(k.replace(' ', '-')) - np.datetime64('2000-01-01')).astype(int) + 2451544.5
        if k > last: last = k
        if not lo < dj[k] < hi: continue
        d = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56] or 0) / 3600; d = -d if l[44] == '-' else d
        if not d0 < d < d1: continue
        r = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); buf.append((dj[k] + float('0' + l[25:32].strip()), r, d, l.rstrip())); n += 1
        if len(buf) > 200000: flush()
    except ValueError: pass
flush(); print('ITF lines', nall, 'newest date', last, '; in the Dec range, 2000-2026:', n)
for nm, H in (('orbit4, 60 arcsec', hit4), ('orbit B, wide', hitB)):
    print(nm + ': observations near the place at their own time:', len(H))
    for h in sorted(H)[:25]: print('    ', h)
