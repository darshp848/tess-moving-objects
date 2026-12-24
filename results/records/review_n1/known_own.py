"""Reviewer, step 4. Is N1 a catalogued object? Own checks.
known_own.py MPCORB.gz DE440s.bsp ITF.gz
(1) MPCORB (file of 24 Dec 2026): objects with similar elements; all objects by two-body place on 4 dates.
(2) MPC isolated tracklet file: every observation within 90 arcsec of the N1 place at its own time, 2000 to 2026.
The N1 path is my own orbit B (TESS + CFHT, no ZTF)."""
import sys, gzip, numpy as np, json, time
from astropy.time import Time
sys.argv_keep = sys.argv; import own_orbit as oo
XB = np.array(json.load(open('own_orbit.json'))['B']['state']) if len(sys.argv) > 4 else np.array([-2.645825357884, 9.802037246100, 10.90182777328, -5.210219371199e-03, -1.334268910236e-03, 1.186122203101e-06])
K = oo.K; AU = oo.AU; kgauss = 0.01720209895
def unpack_epoch(s):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[s[0]] + int(s[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    return Time('%04d-%02d-%02d' % (c, f(s[3]), f(s[4])), scale='tt').jd
t0 = time.time(); rows = []; names = []; ep_cache = {}
for l in gzip.open(sys.argv[1], 'rt', encoding='latin1'):
    if len(l) < 160 or not l[26:35].strip(): continue
    try:
        e = l[20:25]; H = float(l[8:13]) if l[8:13].strip() else np.nan
        rows.append((ep_cache[e] if e in ep_cache else ep_cache.setdefault(e, unpack_epoch(e)), float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), float(l[70:79]), float(l[92:103]), H)); names.append(l[0:7].strip() + ' | ' + l[166:194].strip() + ' | obs ' + l[117:122].strip() + ' opp ' + l[123:126].strip() + ' arc ' + l[127:136].strip() + ' | last ' + l[194:202])
    except (ValueError, KeyError): pass
A = np.array(rows); print('MPCORB orbits read', len(A), 'in %.0f s' % (time.time() - t0), 'newest last-observation date', max(n[-8:] for n in names), flush=True)
ep, M0, peri, node, inc, ecc, a, H = A.T
m = (np.abs(a - 27) < 7) & (np.abs(ecc - 0.45) < 0.15) & (np.abs(inc - 24.9) < 6)
print('(1a) elements a 20-34, e 0.30-0.60, i 18.9-30.9:', m.sum())
for i in np.where(m)[0]: print('    a %.2f e %.3f i %.2f node %.1f peri %.1f M %.1f H %.1f  %s' % (a[i], ecc[i], inc[i], node[i], peri[i], M0[i], H[i], names[i]))
m = (np.abs(inc - 24.885) < 1.0) & (np.abs((node - 25.6 + 180) % 360 - 180) < 5) & (a > 8)
print('(1b) same orbit plane (i within 1 deg, node within 5 deg of 24.885, 25.60), a > 8:', m.sum())
for i in np.where(m)[0]: print('    a %.2f e %.3f i %.2f node %.1f peri %.1f M %.1f H %.1f  %s' % (a[i], ecc[i], inc[i], node[i], peri[i], M0[i], H[i], names[i]))
def places(jd):
    """Two-body geocentric RA, Dec of every MPCORB orbit at jd (TT ~ TDB)."""
    ok = (ecc < 0.999) & (a > 0); n = kgauss / np.where(ok, a, 1) ** 1.5; M = np.radians(M0) + n * (jd - ep); E = M.copy()
    for _ in range(60): E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    xp = a * (np.cos(E) - ecc); yp = a * np.sqrt(np.clip(1 - ecc ** 2, 0, None)) * np.sin(E); w, O, i = np.radians(peri), np.radians(node), np.radians(inc)
    x = (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i)) * xp + (-np.sin(w) * np.cos(O) - np.cos(w) * np.sin(O) * np.cos(i)) * yp
    y = (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i)) * xp + (-np.sin(w) * np.sin(O) + np.cos(w) * np.cos(O) * np.cos(i)) * yp
    z = np.sin(w) * np.sin(i) * xp + np.cos(w) * np.sin(i) * yp; e = np.radians(23.4392911); y, z = y * np.cos(e) - z * np.sin(e), y * np.sin(e) + z * np.cos(e)
    sun = K[0, 10].compute(jd) / AU; g = (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU; X = np.array([x, y, z]) + (sun - g)[:, None]; d = np.linalg.norm(X, axis=0)
    return np.degrees(np.arctan2(X[1], X[0])) % 360, np.degrees(np.arcsin(X[2] / d)), d, ok
dates = ['2009-12-14', '2015-01-15', '2020-01-07', '2022-01-14', '2026-12-24']; ob = [oo.earth_site(Time(d).mjd, None) for d in dates]; me = oo.sky(XB, ob)
print('(1c) two-body places of all MPCORB orbits against N1 (orbit B, geocentre):')
for d, o, s in zip(dates, ob, me):
    ra, de, dist, ok = places(o[0]); sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(s[1])) + np.cos(np.radians(de)) * np.cos(np.radians(s[1])) * np.cos(np.radians(ra - s[0])), -1, 1)))
    near = np.where(ok & (sep < 0.5))[0]; far = np.where(ok & (sep < 3.0) & (a > 6))[0]
    print('  %s N1 at RA %.4f Dec %+.4f delta %.2f: any orbit within 0.5 deg: %d; orbits with a > 6 au within 3 deg: %d' % (d, s[0], s[1], s[2], len(near), len(far)))
    for i in sorted(set(near) | set(far), key=lambda i: sep[i])[:12]: print('      sep %.3f deg  a %.2f e %.3f i %.1f delta %.1f H %.1f  %s  (epoch gap %.0f yr)' % (sep[i], a[i], ecc[i], inc[i], dist[i], H[i], names[i], abs(o[0] - ep[i]) / 365.25))
sys.stdout.flush()
# (2) isolated tracklets
from scipy.interpolate import CubicSpline
lo, hi = 2451544.5, 2461400.5; T = np.arange(lo, hi, 2.0); P = oo.orbit(XB, lo - 5, hi + 5); U = []
for t in T:
    g = (K[0, 3].compute(t) + K[3, 399].compute(t)) / AU; d = np.linalg.norm(P(t) - g); D = P(t - d / oo.CL) - g; U.append(D / np.linalg.norm(D))
U = np.array(U); cs = CubicSpline(T, U); dec = np.degrees(np.arcsin(U[:, 2])); d0, d1 = dec.min() - 0.5, dec.max() + 0.5; print('(2) ITF: N1 path Dec %.1f to %.1f in 2000-2026' % (dec.min(), dec.max()), flush=True)
n = 0; nall = 0; buf = []; hit = []; dj = {}; last = ''
def flush():
    global buf
    if not buf: return
    t = np.array([b[0] for b in buf]); r = np.radians([b[1] for b in buf]); d = np.radians([b[2] for b in buf]); u_ = np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]; q = cs(t); q /= np.linalg.norm(q, axis=1)[:, None]; s = np.degrees(np.linalg.norm(u_ - q, axis=1)) * 3600
    for i in np.where(s < 90)[0]: hit.append((round(float(s[i]), 1), buf[i][3]))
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
flush(); print('    ITF lines', nall, 'newest date', last, '; in the Dec range and 2000-2026:', n, '; within 90 arcsec of N1 at their own time:', len(hit))
for h in sorted(hit)[:30]: print('     ', h)
