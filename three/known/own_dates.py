"""Every orbit anybody lists, carried to the dates of our own images. own_dates.py ORBITS.json POSITIONS.json OUT.json TABLE.csv...   (tables: JPL, Giorgi S1, SkyDex orbits)
All 1.6 million orbits of the Center's file, its comets and the tables. Our place is good to 0.1 arcsec at our own dates, so this test does not depend on our orbit.
Listed: within 0.1 deg of our place on the middle date with a motion within 20 percent or 3 arcsec an hour, and everything within 60 arcsec. For orbits with a short arc or grade 6 to 9 also up to 1 deg."""
import sys, gzip, json, numpy as np, core, screen_orb as so
O = json.load(open(sys.argv[1])); P = json.load(open(sys.argv[2])); L = []
for f in ('MPCORB.DAT.gz', 'DAILY.DAT'):
    for l in (gzip.open(core.DL / 'mpc' / f, 'rt', encoding='latin1') if f.endswith('gz') else open(core.DL / 'mpc' / f, encoding='latin1')):
        if len(l) < 202 or l[0] == '-': continue
        try: e, a, n, ep = float(l[70:79]), float(l[92:103]), float(l[80:91]), so.ej(l[20:25])
        except (ValueError, KeyError): continue
        m = (float(l[26:35]) + 180) % 360 - 180; L.append((l[166:194].strip(), a * (1 - e), e, float(l[59:68]), float(l[48:57]), float(l[37:46]), ep - m / n, ep, 'days' in l[127:136] or l[105] in '6789', l[117:136].strip()))
n0 = len(L); L += [(x[0], *x[1:8], True, 'comet') for x in so.mpc() if x[11] == 'comet']
for f in sys.argv[4:]:
    for x in so.table(f): L.append((x[0], *x[1:8], True, str(x[12])))
print('orbits', len(L), 'of them numbered and unnumbered asteroids', n0, flush=True); V = np.array([x[1:8] for x in L], float); q, e, i, om, w, tp, ep = V.T; short = np.array([x[8] for x in L]); out = {}
ob = {}; KEY = [k for k in O if k in P]
for k in KEY:
    j = [core.utc2tdb(np.array([(lambda s: 2440587.5 + np.datetime64(s.rstrip('Z'), 'ms').astype(float) / 864e5)(r['utc_mid'])]))[0] for r in P[k]['positions']]; t = float(np.sort(j)[len(j) // 2]); T = np.array([t - 1, t, t + 1]); ob[k] = T, core.earth(T)
for k in KEY:
    T, E = ob[k]; o = O[k]; D = core.look(np.array(o['state']), o['epoch'], T, E, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; v0 = (D[2] - D[0]) / 48 * core.AS; near = []; bad = 0
    for s in range(0, len(L), 200000):
        z = slice(s, s + 200000); n = len(q[z]); U, _ = so.places(q[z], e[z], *map(np.radians, (i[z], om[z], w[z])), tp[z], ep[z], np.tile(T, (n, 1)), np.tile(E, (n, 1, 1)), so.Q, core.P, core.MASS, core.TG); d = 2 * np.degrees(np.arcsin(np.minimum(np.linalg.norm(U - D, axis=2) / 2, 1))); v = (U[:, 2] - U[:, 0]) / 48 * core.AS; dv = np.linalg.norm(v - v0, axis=1); bad += int((~np.isfinite(d[:, 1])).sum())
        for y in np.flatnonzero(d[:, 1] < 1): near.append((float(d[y, 1]), float(dv[y]), s + int(y)))
    V0 = float(np.linalg.norm(v0)); near.sort(); g = lambda x: dict(name=L[x[2]][0], sep_arcsec=round(x[0] * 3600, 1), motion_differs_by=round(x[1], 2), short_or_poor=bool(short[x[2]]), arc=L[x[2]][9], a=round(float(q[x[2]] / (1 - e[x[2]])), 2) if e[x[2]] != 1 else None, e=round(float(e[x[2]]), 3), i=round(float(i[x[2]]), 2)); like = lambda x: x[1] <= max(3, .2 * V0)
    r = out[k] = dict(date_jd_tdb=float(ob[k][0][1]), our_motion_arcsec_per_hour=round(V0, 2), orbits=len(L), not_computed=bad, within_1deg=len(near), nearest=[g(x) for x in near[:3]], within_60arcsec=[g(x) for x in near if x[0] * 3600 < 60], like_motion_within_01deg=[g(x) for x in near if x[0] < .1 and like(x)], like_motion_poor_orbits_within_1deg=[g(x) for x in near if short[x[2]] and like(x)][:15], nearest_like_motion=[g(x) for x in near if like(x)][:3])
    print(k, json.dumps({a: b for a, b in r.items()})[:2500], flush=True)
json.dump(out, open(sys.argv[3], 'w'), indent=0)
