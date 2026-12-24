import gzip, json, numpy as np, sys
P = json.load(open('/home/user/data/fu/review_s6/misc/places.json'))
def unpack(s):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[s[0]] + int(s[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    y, m, d = c, f(s[3]), f(s[4]); a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - .5
rows = []; names = []; started = False; n = 0
for l in gzip.open('/home/user/data/mpc/MPCORB.DAT.gz', 'rt', errors='replace'):
    if not started:
        started = l.startswith('-----'); continue
    if len(l) < 103 or not l[92:103].strip(): continue
    try: rows.append((unpack(l[20:25]), float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), float(l[70:79]), float(l[92:103]), float(l[8:13] or 99))); names.append(l[:7].strip() + '|' + l[166:194].strip() + '|' + l[194:202].strip())
    except Exception: n += 1
R = np.array(rows); names = np.array(names); print('MPCORB orbits', len(R), 'unparsed', n)
ep, M, w, O, i, e, a, H = R.T
# elements
g = (np.abs(a - 20.28) < 3) & (np.abs(e - .348) < .12) & (np.abs(i - 18.96) < 4)
print('elements near (a +-3, e +-0.12, i +-4):', g.sum())
for k in np.flatnonzero(g): print('  ', names[k], 'a e i node peri M H', a[k], e[k], i[k], O[k], w[k], M[k], H[k], 'node diff', round((O[k] - 122.28 + 180) % 360 - 180, 1))
g2 = (np.abs(a - 20.28) < 6) & (np.abs(i - 18.96) < 8) & (np.abs((O - 122.28 + 180) % 360 - 180) < 15); print('wider (a +-6, i +-8, node +-15):', g2.sum(), [(names[k], a[k], e[k], i[k], O[k]) for k in np.flatnonzero(g2)][:20])
# two-body positions, geocentric, all orbits
from jplephem.spk import SPK
S = SPK.open('/home/user/data/jpl/de440s.bsp'); AU = 149597870.7; k2 = 0.01720209895**2; eps = np.radians(23.4392911111)
def place(jd):
    n_ = np.sqrt(k2 / a**3); Mt = np.radians(M) + n_ * (jd - ep); E = Mt.copy()
    for _ in range(30): E = E - (E - e * np.sin(E) - Mt) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E); cw, sw, cO, sO, ci, si = np.cos(np.radians(w)), np.sin(np.radians(w)), np.cos(np.radians(O)), np.sin(np.radians(O)), np.cos(np.radians(i)), np.sin(np.radians(i))
    X = (cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y; Y = (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y; Z = sw * si * x + cw * si * y
    Ye = Y * np.cos(eps) - Z * np.sin(eps); Ze = Y * np.sin(eps) + Z * np.cos(eps); earth = (S[0, 3].compute(jd) + S[3, 399].compute(jd) - S[0, 10].compute(jd)) / AU
    d = np.c_[X, Ye, Ze] - earth; rho = np.linalg.norm(d, axis=1); return d / rho[:, None], rho, np.sqrt(X * X + Y * Y + Z * Z)
ok = e < 1; hits = {}
for d, m, ra, de, dl, hr in P:
    if m < 58400: continue
    u, rho, r = place(m + 2400000.5); t = np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]); sep = np.degrees(np.arccos(np.clip(u @ t, -1, 1)))
    near = np.flatnonzero(sep < .5); print(d, 'orbits within 0.5 deg:', len(near), ' with r > 8 au:', [(names[k], round(sep[k], 3), round(r[k], 1)) for k in near if r[k] > 8], ' nearest of all:', names[np.argmin(sep)], round(sep.min(), 3), 'r', round(r[np.argmin(sep)], 2))
    for k in near: hits[k] = hits.get(k, 0) + 1
    far = np.flatnonzero((sep < 3) & (r > 8)); print('     r > 8 au within 3 deg:', [(names[k], round(sep[k], 2), round(r[k], 1)) for k in far])
print('orbits within 0.5 deg on 2 or more dates:', [(names[k], v) for k, v in hits.items() if v > 1])
