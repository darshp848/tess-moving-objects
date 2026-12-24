"""Reviewer: known-object checks of the reviewer's orbit (4 DECam places + 2 TESS peaks).
A elements vs MPCORB; B place of every MPCORB orbit (two-body from its epoch) on 7 dates; C supp.json by elements; D sb_ident answers; E MPC isolated tracklets along the orbit to 2026 with a chance rate."""
import json, gzip, sys, numpy as np
from astropy.time import Time
from orb import *
D = '/home/user/data/fu/review_s32/'; import os; F = json.load(open(D + os.environ.get('ORB', 'orbit_all.json'))); S0 = np.array(F['state']); C = np.array(F['cov']); EL = F['el']
print('reviewer orbit:', {k: round(v, 4) for k, v in EL.items()})
rng = np.random.default_rng(3); ORB = [Orbit(s, F['jd0'], span=(2458300., 2461500.)) for s in [S0] + list(rng.multivariate_normal(S0, C, 24))]
def eph(jd):          # geocentric RA, Dec and 1-sigma spread (arcsec) of the clones
    e = earth(jd); P = np.array([o.radec(jd, e)[:2] for o in ORB]); d = (P[1:] - P[0]) * 3600 * [np.cos(np.radians(P[0, 1])), 1]; return P[0, 0], P[0, 1], float(np.hypot(*d.std(0)))
def sep(r1, d1, r2, d2):
    r1, d1, r2, d2 = map(np.radians, (r1, d1, r2, d2)); return np.degrees(np.arccos(np.clip(np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(r1 - r2), -1, 1)))
if 'A' in sys.argv[1]:
    PK = '0123456789ABCDEFGHIJKLMNOPQRSTUV'; rows = []; names = []
    with gzip.open('/home/user/data/mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
        for l in f:
            if l.startswith('-----'): break
        for l in f:
            try:
                M, w, O, i, e, a = [float(l[p:q]) for p, q in ((26, 35), (37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]; p = l[20:25]
                ep = 367 * (y := {'I': 1800, 'J': 1900, 'K': 2000}[p[0]] + int(p[1:3])) - (7 * (y + ((mo := PK.index(p[3])) + 9) // 12)) // 4 + 275 * mo // 9 + PK.index(p[4]) + 1721013.5
            except Exception: continue
            rows.append((a, e, i, O, w, M, ep)); names.append((l[166:194].strip() or l[:7].strip()) + ' last ' + l[194:202])
    R = np.array(rows); names = np.array(names); print('MPCORB orbits read:', len(R), 'file date line count ok')
    a, e, i, O, w, M, ep = R.T
    # A: elements
    dn = (O - EL['node'] + 180) % 360 - 180; k = (abs(i - EL['i']) < 3) & (abs(dn) < 5) & (a > 8) & (a < 40)
    print('A. MPCORB orbits with i within 3 deg, node within 5 deg, a 8 to 40 au:', k.sum())
    for j in np.flatnonzero(k): print('   ', names[j], 'a %.2f e %.3f i %.2f node %.2f peri %.2f' % (a[j], e[j], i[j], O[j], w[j]))
    score = np.hypot(np.hypot((i - EL['i']) / 1., dn / 1.), np.hypot((a - EL['a']) / EL['a'] / .03, (e - EL['e']) / .03)); o = np.argsort(score)[:5]
    print('   nearest five by a scaled distance in (a, e, i, node):')
    for j in o: print('   ', names[j], 'a %.2f e %.3f i %.2f node %.2f' % (a[j], e[j], i[j], O[j]))
    # B: place on dates, two-body, heliocentric ecliptic -> equatorial, seen from the Earth's centre
    eps = np.radians(23.4392911); ce, se = np.cos(eps), np.sin(eps)
    for lab, iso in (('DECam 1 Nov 2018', '2018-11-01T06:10'), ('TESS S5', '2018-11-29T12:00'), ('DECam 15 Sep 2019', '2019-09-15T08:51'), ('DECam 9 Oct 2019', '2019-10-09T08:59'), ('TESS S32', '2020-12-03T18:00'), ('2023-11-01', '2023-11-01T00:00'), ('2026-12-24', '2026-12-24T00:00')):
        jd = Time(iso, scale='utc').tdb.jd; n = 0.01720209895 / a ** 1.5; m = np.radians(M) + n * (jd - ep); E = m.copy()
        with np.errstate(all='ignore'):
            for _ in range(60): E = E - (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
            x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E); cw, sw, cO, sO, ci, si = np.cos(np.radians(w)), np.sin(np.radians(w)), np.cos(np.radians(O)), np.sin(np.radians(O)), np.cos(np.radians(i)), np.sin(np.radians(i))
            X = (cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y; Y = (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y; Z = sw * si * x + cw * si * y
        P = np.c_[X, ce * Y - se * Z, se * Y + ce * Z] + body(10, jd) - earth(jd); dist = np.linalg.norm(P, axis=1); ra = np.degrees(np.arctan2(P[:, 1], P[:, 0])) % 360; de = np.degrees(np.arcsin(P[:, 2] / dist))
        r0, d0, sg = eph(jd); s = sep(ra, de, r0, d0); s[~np.isfinite(s)] = 999; o = np.argsort(s)[:3]; far = np.flatnonzero((s < 2) & (dist > 8))
        print('B. %s: ours RA %.4f Dec %.4f (spread %.1f"). Nearest MPCORB orbits (two-body): %s. Orbits farther than 8 au within 2 deg: %s' % (lab, r0, d0, sg, '; '.join('%s %.3f deg, %.1f au' % (names[j], s[j], dist[j]) for j in o), '; '.join('%s %.2f deg %.1f au' % (names[j], s[j], dist[j]) for j in far) or 'none'))
if 'C' in sys.argv[1]:
    L = json.load(open('/home/user/data/supp.json')); out = []
    for x in L:
        try: out.append((np.hypot(np.hypot(x['i'] - EL['i'], ((x['node'] or 0) - EL['node'] + 180) % 360 - 180 if x.get('node') is not None else 0), 30 * (x['a'] - EL['a']) / EL['a']), x))
        except Exception: pass
    out.sort(key=lambda t: t[0]); print('C. supp.json: %d rows, %d usable. Rows with i within 3 deg and a 12 to 25 au: %d. Nearest three:' % (len(L), len(out), sum(1 for _, x in out if abs(x['i'] - EL['i']) < 3 and 12 < x['a'] < 25)))
    for s_, x in out[:3]: print('   ', {k: x.get(k) for k in ('name', 'mpc', 'a', 'e', 'i', 'node', 'src')})
if 'D' in sys.argv[1]:
    for n in ('181101', '190915', '191009', '181101c', '191009c'):
        try: j = json.load(open(D + f'sb_{n}.json'))
        except Exception: continue
        print('D. sb_ident', n, {k: j.get(k) for k in ('n_first_pass', 'n_second_pass')}, 'fields', j.get('fields_second', j.get('fields_first')))
        for r in j.get('data_second_pass', j.get('data_first_pass', [])) or []: print('   ', r)
if 'E' in sys.argv[1]:
    # every isolated tracklet detection since July 2018 in a wide box, compared with the geocentric place
    T, RA, DE, LN = [], [], [], []; cache = {}
    with gzip.open('/home/user/data/mpc/itf.txt.gz', 'rt', encoding='latin1') as f:
        for l in f:
            if l[15:19] < '2018' or (l[15:19] == '2018' and l[20:22] < '07') or l[14] in 'sRrvXx': continue
            try:
                r = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600)
                if not 55 < r < 125: continue
                d = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
                if not -15 < d < 35: continue
                k = l[15:25]
                if k not in cache: cache[k] = Time(k.strip().replace(' ', '-'), scale='utc').tdb.jd
                T.append(cache[k] + float('0' + l[25:32].strip())); RA.append(r); DE.append(d); LN.append(l.rstrip())
            except Exception: continue
    T, RA, DE = map(np.array, (T, RA, DE)); print('E. isolated-tracklet detections since July 2018 in the wide box RA 55-125, Dec -15..35:', len(T), 'dates', Time(T.min(), format='jd').iso[:10], 'to', Time(T.max(), format='jd').iso[:10])
    g = np.arange(2458300., min(2461480., T.max() + 2), 2.); from scipy.interpolate import CubicSpline
    Eg = np.array([eph(j) for j in g]); cs = CubicSpline(g, Eg); p = cs(T); s = sep(RA, DE, p[:, 0], p[:, 1]) * 3600; tol = np.maximum(6., 3 * p[:, 2])
    print('   spread of the orbit (1 sigma): %s' % ', '.join('%s %.0f"' % (Time(j, format='jd').iso[:7], cs(j)[2]) for j in (2458500, 2459200, 2459900, 2460600, 2461300)))
    hit = np.flatnonzero(s < tol); near = np.flatnonzero(s < 20 * tol); ring = ((s < 600) & (s > tol)).sum(); exp = (np.where(s < 600, (tol / 600.) ** 2, 0)).sum()
    print('   detections within max(6", 3 sigma) of the orbit: %d. Within 10 arcmin: %d. Expected by chance (each detection within 10 arcmin, weighted by the area ratio): %.3f' % (len(hit), (s < 600).sum(), exp))
    for j in np.argsort(s)[:8]: print('   %7.1f" (tol %.0f")  %s' % (s[j], tol[j], LN[j]))
    by = {}
    for j in np.flatnonzero(s < 3600): y = Time(T[j], format='jd').iso[:4]; by[y] = by.get(y, 0) + 1
    print('   detections within 1 deg of the orbit, by year (shows where surveys looked):', by)
