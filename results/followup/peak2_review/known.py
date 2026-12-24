"""Compare with MPCORB: by elements and by place. Own two-body propagation of catalogue orbits to the tracklet date."""
import gzip, numpy as np, json, orb
def unpack_epoch(s):
    c = {'I': 1800, 'J': 1900, 'K': 2000}; d = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    from astropy.time import Time
    return c[s[0]] + int(s[1:3]), d(s[3]), d(s[4])
rows = []
with gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
    start = False
    for L in f:
        if L.startswith('-----'): start = True; continue
        if not start or len(L) < 103: continue
        try: rows.append((L[:7], L[20:25], float(L[26:35]), float(L[37:46]), float(L[48:57]), float(L[59:68]), float(L[70:79]), float(L[92:103]), L[166:194].strip(), L[194:202], L[8:13], L[117:122], L[127:136]))
        except ValueError: pass
print(len(rows), 'orbits')
M, w, node, inc, e, a = [np.array([r[k] for r in rows]) for k in range(2, 8)]
y, m, d = np.array([unpack_epoch(r[1]) for r in rows]).T
jd0 = 367 * y - (7 * (y + (m + 9) // 12)) // 4 + (275 * m) // 9 + d + 1721013.5
# 1 elements
A = dict(a=27.5625, e=0.3568, i=31.512, node=300.153, peri=189.975)
dn = (node - A['node'] + 180) % 360 - 180; dw = (w - A['peri'] + 180) % 360 - 180
score = np.hypot(np.hypot((a - A['a']) / 2, (e - A['e']) / .1), np.hypot((inc - A['i']) / 2, dn / 4))
k = np.argsort(score)[:8]
print('nearest by a,e,i,node:')
for j in k: print(rows[j][0], rows[j][8], f'a {a[j]:.2f} e {e[j]:.3f} i {inc[j]:.2f} node {node[j]:.2f} peri {w[j]:.2f} last {rows[j][9]} nobs {rows[j][11]} arc {rows[j][12]}')
print('count a 20-40, |di|<3, |dnode|<6:', int(((a > 20) & (a < 40) & (abs(inc - A['i']) < 3) & (abs(dn) < 6)).sum()))
# 2 place: two-body heliocentric propagation of all a>5 orbits (and all with q>3) to chosen dates
def place(jd, sel):
    n = 0.01720209895 / a[sel]**1.5; Mm = np.radians(M[sel]) + n * (jd - jd0[sel]); E = Mm.copy()
    for _ in range(60): E = E - (E - e[sel] * np.sin(E) - Mm) / (1 - e[sel] * np.cos(E))
    x = a[sel] * (np.cos(E) - e[sel]); yy = a[sel] * np.sqrt(1 - e[sel]**2) * np.sin(E)
    cw, sw, cn, sn, ci, si = [fn(np.radians(v[sel])) for v in (w, node, inc) for fn in (np.cos, np.sin)]
    X = (cn * cw - sn * sw * ci) * x + (-cn * sw - sn * cw * ci) * yy; Y = (sn * cw + cn * sw * ci) * x + (-sn * sw + cn * cw * ci) * yy; Z = si * sw * x + si * cw * yy
    eps = np.radians(23.4392911111); P = np.array([X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)])
    sun = orb.K[0, 10].compute(jd) / orb.AU; ea = orb.earth(jd); dd = P + sun[:, None] - ea[:, None]; rho = np.linalg.norm(dd, axis=0)
    return np.degrees(np.arctan2(dd[1], dd[0])) % 360, np.degrees(np.arcsin(dd[2] / rho)), rho
sel = np.where((e < 0.999) & (a > 0))[0]
for name, jd, ra0, de0 in [('LA10352 2025-12-21.486', 2461030.98629, 15 * (6 + 49 / 60 + 49.326 / 3600), 35 + 44 / 60 + 7.96 / 3600), ('C1M26YP 2026-01-17.319', 2461057.819, 15 * (6 + 44 / 60 + 1.85 / 3600), 35 + 37 / 60 + 8.2 / 3600), ('TESS S19 2019-12-10', 2458827.5, 66.5403, 47.4474)]:
    ra, de, rho = place(jd, sel); sep = np.hypot((ra - ra0) * np.cos(np.radians(de0)), de - de0) * 60
    k = np.argsort(sep)[:6]; print(name, 'nearest catalogue objects (arcmin, two-body, geocentric):')
    for j in k: print('   ', rows[sel[j]][0], rows[sel[j]][8], f'{sep[j]:.2f} arcmin, delta {rho[j]:.2f} au, a {a[sel[j]]:.2f}')
    far = sel[(sep < 120) & (rho > 8)]; print('   within 2 deg and beyond 8 au:', [(rows[j][8], round(float(a[j]), 1)) for j in far])
