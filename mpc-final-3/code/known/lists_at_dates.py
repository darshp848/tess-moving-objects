"""Listed distant objects, short-arc objects and comets carried by their own orbits (Sun and giant planets) to the dates of the added positions, and nearest orbits.
lists_at_dates.py ORBITS.json POSITIONS.json JPL.csv OUT.json   Control: 136199 Eris and other places against JPL Horizons (HORIZONS.json as 5th argument)."""
import sys, json, numpy as np, core, screen_orb as so, ours
O = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); HZ = json.load(open(sys.argv[5])); out = {}
LL = {'MPC orbit files (distant; other with short arc or U 6-9; comets)': so.mpc(), 'JPL (a > 5 or q > 4.5 or e >= 1 or i > 90; all comets; TNO, CEN)': so.table(sys.argv[3])}
N = []
for k in ('A19', 'A32', 'A5', 'A24'):
    for d in sorted({p['utc_mid'][:10] for p in A[k]['positions']}): N.append((k, d, next(p for p in A[k]['positions'] if p['utc_mid'][:10] == d)))
pole = lambda i, n: np.stack([np.sin(i) * np.sin(n), -np.sin(i) * np.cos(n), np.cos(i)], -1)
for nm, L in LL.items():
    V = np.array([l[1:10] for l in L], float); q, e, i, om, w, tp, ep, a, b = V.T; r = out[nm] = dict(objects=len(L), dates={}, orbits={})
    for s in range(0, len(N), 3):
        G = N[s:s + 3]; J = np.array([ours.iso(g[2]['utc_mid']) for g in G]); T = np.full((len(L), 3), np.nan); OB = np.full((len(L), 3, 3), np.nan)
        for m, g in enumerate(G): T[:, m] = core.utc2tdb(J[m]); OB[:, m] = core.ground(J[m:m + 1], g[2]['stn'])[0]
        U, _ = so.places(q, e, *map(np.radians, (i, om, w)), tp, ep, T, OB, so.Q, core.P, core.MASS, core.TG)
        U2, _ = so.places(q, e, *map(np.radians, (i, om, w)), tp, ep, T + 1 / 24, OB + (np.stack([core.earth(np.array([core.utc2tdb(J[m]) + 1 / 24]))[0] - core.earth(np.array([core.utc2tdb(J[m])]))[0] if m < len(G) else np.zeros(3) for m in range(3)]))[None], so.Q, core.P, core.MASS, core.TG)
        for m, (k, d, p) in enumerate(G):
            u = core.unit(p['ra_deg'], p['dec_deg']); F = core.frame(u); x = np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(U[:, m] - u, axis=1) / 2, 0, 1))); y = np.where(np.isfinite(x), x, 999); o = np.argsort(y)[:4]; v = lambda j: [round(float(z), 2) for z in (U2[j, m] - U[j, m]) @ F[:2].T * core.AS]
            h = HZ[f'{k} {d}']['136199 Eris']; c = [j for j in range(len(L)) if '136199' in L[j][0]]; ck = round(float(np.linalg.norm(U[c[0], m] - core.unit(h[0], h[1])) * core.AS), 2) if c else 'not in this list by number'
            r['dates'][f'{k} {d}'] = dict(without_a_place=int((y > 900).sum()), within_3arcmin=[dict(name=L[j][0], sep_arcsec=round(float(y[j] * 3600), 1), motion=v(j)) for j in np.flatnonzero(y < .05)], nearest=[dict(name=L[j][0], sep_deg=round(float(y[j]), 3), motion_east_north=v(j), cls=L[j][11], arc=L[j][12]) for j in o], control_eris_arcsec=ck); print(nm[:3], k, d, [(z['name'], z['sep_deg'], z['motion_east_north']) for z in r['dates'][f'{k} {d}']['nearest'][:2]], 'Eris', ck, flush=True)
    for k in ('A19', 'A32', 'A5', 'A24'):
        E = O[k]['el']; pl = np.degrees(np.arccos(np.clip(pole(np.radians(i), np.radians(om)) @ pole(*np.radians([E['i'], E['node']])), -1, 1))); aa = np.abs(1 - e) / q; s = np.sqrt((pl / 5)**2 + ((q / E['q'] - 1) / .1)**2 + ((e - E['e']) / .05)**2); s = np.where(np.isfinite(s), s, 999); o = np.argsort(s)[:5]; pz = np.where(np.isfinite(pl) & (np.abs(q / E['q'] - 1) < .2), pl, 999); o2 = np.argsort(pz)[:3]
        rec = lambda j: dict(name=L[j][0], score=round(float(s[j]), 2), plane_deg=round(float(pl[j]), 2), a=round(float(q[j] / (1 - e[j])), 2) if e[j] != 1 else None, e=round(float(e[j]), 4), i=round(float(i[j]), 2), node=round(float(om[j]), 2), peri=round(float(w[j]), 1), q=round(float(q[j]), 2), arc=L[j][12]); r['orbits'][k] = dict(nearest=[rec(j) for j in o], nearest_plane_q_within_20pct=[rec(j) for j in o2]); print(k, r['orbits'][k]['nearest'][:3], r['orbits'][k]['nearest_plane_q_within_20pct'][:1])
    json.dump(out, open(sys.argv[4], 'w'), indent=1)
