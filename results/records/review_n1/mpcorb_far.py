"""Reviewer: MPCORB orbits with a > 6 au (or e > 0.9) nearest to N1 on five dates, two-body. mpcorb_far.py MPCORB.gz DE440s.bsp"""
import sys, gzip, numpy as np, json
from astropy.time import Time
import own_orbit as oo
K = oo.K; AU = oo.AU; kg = 0.01720209895; rows = []; names = []; ec = {}
def ue(s):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[s[0]] + int(s[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55; return Time('%04d-%02d-%02d' % (c, f(s[3]), f(s[4])), scale='tt').jd
for l in gzip.open(sys.argv[1], 'rt', encoding='latin1'):
    if len(l) < 160 or not l[26:35].strip(): continue
    try:
        a = float(l[92:103]); e = float(l[70:79])
        if a < 6 and e < 0.9: continue
        k = l[20:25]; ep = ec[k] if k in ec else ec.setdefault(k, ue(k)); rows.append((ep, float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), e, a)); names.append(l[166:194].strip() + ' opp ' + l[123:126].strip())
    except (ValueError, KeyError): pass
A = np.array(rows); ep, M0, peri, node, inc, ecc, a = A.T; print('orbits with a > 6 au or e > 0.9:', len(A))
xB = np.array(json.load(open('own_orbit.json'))['B']['state'])
for d in ['2009-12-14', '2015-01-15', '2020-01-07', '2022-01-14', '2026-12-24']:
    jd, g = oo.earth_site(Time(d).mjd, None); s = oo.sky(xB, [(jd, g)])[0]; ok = (ecc < 0.999)
    n = kg / np.where(ok, a, 1) ** 1.5; M = np.radians(M0) + n * (jd - ep); E = M.copy()
    for _ in range(80): E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    xp = a * (np.cos(E) - ecc); yp = a * np.sqrt(np.clip(1 - ecc ** 2, 0, None)) * np.sin(E); w, O, i = np.radians(peri), np.radians(node), np.radians(inc)
    x = (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i)) * xp + (-np.sin(w) * np.cos(O) - np.cos(w) * np.sin(O) * np.cos(i)) * yp
    y = (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i)) * xp + (-np.sin(w) * np.sin(O) + np.cos(w) * np.cos(O) * np.cos(i)) * yp
    z = np.sin(w) * np.sin(i) * xp + np.cos(w) * np.sin(i) * yp; e_ = np.radians(23.4392911); y, z = y * np.cos(e_) - z * np.sin(e_), y * np.sin(e_) + z * np.cos(e_)
    X = np.array([x, y, z]) + (K[0, 10].compute(jd) / AU - g)[:, None]; dist = np.linalg.norm(X, axis=0); ra = np.degrees(np.arctan2(X[1], X[0])) % 360; de = np.degrees(np.arcsin(X[2] / dist))
    sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(s[1])) + np.cos(np.radians(de)) * np.cos(np.radians(s[1])) * np.cos(np.radians(ra - s[0])), -1, 1))); sep[~ok] = 999; k = np.argsort(sep)[:3]
    print(d, 'N1 delta %.1f au; nearest:' % s[2], [('%.2f deg' % sep[j], names[j], 'a %.1f e %.2f i %.1f delta %.1f' % (a[j], ecc[j], inc[j], dist[j])) for j in k])
