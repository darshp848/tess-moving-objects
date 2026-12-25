"""Angle between our places and Mars and the giant planets at the added dates, against the reach of their moons (Hill sphere)."""
import sys, json, numpy as np, core, ours
A = json.load(open(sys.argv[1])); K = core.K; M = {'Mars': (4, 3.23e-7), 'Jupiter': (5, 9.55e-4), 'Saturn': (6, 2.86e-4), 'Uranus': (7, 4.37e-5), 'Neptune': (8, 5.15e-5)}; out = {}
for k in ('A19', 'A32', 'A5', 'A24'):
    for p in A[k]['positions']:
        d = p['utc_mid'][:10]
        if f'{k} {d}' in out: continue
        t = float(core.utc2tdb(ours.iso(p['utc_mid']))); e = core.earth(np.array([t]))[0]; u = core.unit(p['ra_deg'], p['dec_deg']); r = {}
        for n, (i, m) in M.items(): x = K[0, i].compute(t) / core.AU; s = np.linalg.norm(x - K[0, 10].compute(t) / core.AU); g = x - e; D = np.linalg.norm(g); r[n] = dict(angle_deg=round(float(np.degrees(np.arccos(g @ u / D))), 1), hill_deg=round(float(np.degrees(np.arctan(s * (m / 3)**(1 / 3) / D))), 1))
        out[f'{k} {d}'] = r; b = min(r, key=lambda n: r[n]['angle_deg'] / r[n]['hill_deg']); print(k, d, b, r[b])
json.dump(out, open(sys.argv[2], 'w'), indent=1)
