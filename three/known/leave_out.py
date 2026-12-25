"""Each night of ours left out in turn: how far does the place move, against the limit of the position screen? leave_out.py POSITIONS.json OURS.json OUT.json ORBITS_OUT.json (orbits whose move passes half the limit)
Copy of identity-3's program; our places from positions.json, for A34 the TESS track always stays in, and leaving it out is one more case."""
import sys, json, numpy as np, core, screen_pos as sp
from mine import data, ours
D, F, OUT, ORB = sys.argv[1:]; O = json.load(open(F)); PJ = json.load(open(D)); out = {}; orb = {}; yr = lambda j: 2000 + (j - 2451545) / 365.25
for k, o in O.items():
    S, cam = data(k, PJ); X, t0, U, s = sp.prep(o); ng = np.floor(S.t - .2); idx = np.arange(len(S.t)); L = []; cases = [(q, (ng != q) | (idx >= cam)) for q in np.unique(ng[:cam])] + ([('TESS', idx < cam)] if cam < len(S.t) else [])
    for q, m in cases:
        if m[:cam].sum() < 2 or m.sum() < 4: continue
        fr, p, c, conv, V = ours.solve(S.pick(m)); x = dict(state=core.tostate(p, fr.F, fr.o0).tolist(), epoch=fr.t0, p=p.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist()); pr = sp.prep(x); d = 2 * np.degrees(np.arcsin(np.linalg.norm(pr[2] - U, axis=1) / 2)); lim = 30 / 3600 + 5 * s; r = d / lim; g = s < 1; date = 'TESS' if q == 'TESS' else str(np.datetime64('1970-01-01') + int(np.floor(q + .2 + .5 - 2440587.5)))
        L.append(dict(night=date, converged=bool(conv), largest_move_over_limit=round(float(r[g].max()), 2), year=round(float(yr(sp.DAYS[g][r[g].argmax()])), 1), move_arcsec={str(y): round(float(d[np.argmin(abs(yr(sp.DAYS) - y))] * 3600), 1) for y in (1970, 1990, 2005, 2015, 2026.9)}, S_of_the_new_orbit_deg={str(y): round(float(pr[3][np.argmin(abs(yr(sp.DAYS) - y))]), 3) for y in (1970, 1990, 2005, 2015, 2026.9)}))
        if r[g].max() > .5 and q != 'TESS': orb[f'{k}-{date}'] = x
    out[k] = L; print(k, 'nights', len(L)); [print('   ', l) for l in L]
json.dump(out, open(OUT, 'w'), indent=1); json.dump(orb, open(ORB, 'w')); print('orbits passed on', list(orb))
