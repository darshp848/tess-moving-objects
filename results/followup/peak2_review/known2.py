"""Place test: for every MPCORB orbit with a > 5 au (and every orbit with an arc under 60 days), compare its place on ITS last observed date
with the place of orbit B on that date. Short-arc orbits can have wrong elements but are right near their own dates."""
import gzip, numpy as np, json, orb
from astropy.time import Time
rows = []
with gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
    start = False
    for L in f:
        if L.startswith('-----'): start = True; continue
        if not start or len(L) < 202: continue
        try: rows.append((L[:7], L[20:25], float(L[26:35]), float(L[37:46]), float(L[48:57]), float(L[59:68]), float(L[70:79]), float(L[92:103]), L[166:194].strip(), L[194:202], L[127:136].strip(), L[117:122]))
        except ValueError: pass
M, w, node, inc, e, a = [np.array([r[k] for r in rows]) for k in range(2, 8)]
d = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
ep = np.array([Time(f"{ {'I':18,'J':19,'K':20}[r[1][0]] }{r[1][1:3]}-{d(r[1][3]):02d}-{d(r[1][4]):02d}".replace(' ', '')).jd for r in rows[:1]])
import datetime
def jdof(y, m, dd): return 367 * y - (7 * (y + (m + 9) // 12)) // 4 + (275 * m) // 9 + dd + 1721013.5
jd0 = np.array([jdof({'I': 1800, 'J': 1900, 'K': 2000}[r[1][0]] + int(r[1][1:3]), d(r[1][3]), d(r[1][4])) for r in rows])
last = np.array([jdof(int(r[9][:4]), int(r[9][4:6]), int(r[9][6:8])) if r[9].strip().isdigit() else np.nan for r in rows])
short = np.array(['days' in r[10] for r in rows])
sel = np.where(((a > 5) | short) & (e < 0.999) & np.isfinite(last) & (last > 2447900) & (last < 2461420))[0]; print(len(rows), 'orbits;', len(sel), 'tested (a > 5 au or arc in days)')
B = json.load(open('orbitB.json')); f = orb.integrate(np.array(B['state']), B['epoch_jd_tdb'], 2447800., 2461500.)
def kep(jd, s):
    n = 0.01720209895 / a[s]**1.5; Mm = np.radians(M[s]) + n * (jd - jd0[s]); E = Mm + e[s] * np.sin(Mm)
    for _ in range(80): E = E - (E - e[s] * np.sin(E) - Mm) / (1 - e[s] * np.cos(E))
    x = a[s] * (np.cos(E) - e[s]); yy = a[s] * np.sqrt(1 - e[s]**2) * np.sin(E)
    cw, sw = np.cos(np.radians(w[s])), np.sin(np.radians(w[s])); cn, sn = np.cos(np.radians(node[s])), np.sin(np.radians(node[s])); ci, si = np.cos(np.radians(inc[s])), np.sin(np.radians(inc[s]))
    X = (cn * cw - sn * sw * ci) * x + (-cn * sw - sn * cw * ci) * yy; Y = (sn * cw + cn * sw * ci) * x + (-sn * sw + cn * cw * ci) * yy; Z = si * sw * x + si * cw * yy
    eps = np.radians(23.4392911111); return np.array([X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)])
out = []
days = np.unique(last[sel])
for day in days:
    s = sel[last[sel] == day]; jd = day + 0.3
    sun = orb.K[0, 10].compute(jd) / orb.AU; ea = orb.earth(jd); P = kep(jd, s) + sun[:, None] - ea[:, None]; rho = np.linalg.norm(P, axis=0)
    ra = np.degrees(np.arctan2(P[1], P[0])) % 360; de = np.degrees(np.arcsin(P[2] / rho))
    r0, d0, rho0 = orb.radec(f, [jd], '500'); sep = np.hypot((ra - r0[0] + 180) % 360 - 180, de - d0[0]) if False else np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(d0[0])) + np.cos(np.radians(de)) * np.cos(np.radians(d0[0])) * np.cos(np.radians(ra - r0[0])), -1, 1)))
    for j in np.where(sep < 1.0)[0]: out.append((float(sep[j]), rows[s[j]][8], rows[s[j]][9], float(rho[j]), float(rho0[0]), float(a[s[j]]), float(e[s[j]]), float(inc[s[j]]), rows[s[j]][10], short[s[j]]))
out.sort(); print('within 1 deg of orbit B on their own last date:', len(out))
for o in out[:25]: print(f"{o[0]*60:7.2f} arcmin  {o[1]:22s} last {o[2]}  delta {o[3]:6.2f} (ours {o[4]:.2f})  a {o[5]:.2f} e {o[6]:.3f} i {o[7]:.2f}  arc {o[8]}")
json.dump(out, open('known2.json', 'w'))
