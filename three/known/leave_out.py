"""Each night of ours left out in turn: how far does the place move, against the limit of the position screen? leave_out.py REPORT_DIR OURS.json OUT.json ORBITS_OUT.json (orbits whose move passes half the limit)"""
import sys, json, numpy as np, core, ours, screen_pos as sp
D, F, OUT, ORB = sys.argv[1:]; O = json.load(open(F)); out = {}; orb = {}; yr = lambda j: 2000 + (j - 2451545) / 365.25
for k, o in O.items():
    S, j = ours.data(D + ('/signal3_positions.psv' if k == 'A1' else f'/mpc-final/TMOA{int(k[1:]):02d}.psv')); X, t0, U, s = sp.prep(o); ok = sp.DAYS > 2433300.5; ng = np.floor(j - .2); L = []
    for q in np.unique(ng):
        m = ng != q
        if m.sum() < 4: continue
        fr, p, c, conv, V = ours.solve(S.pick(m)); x = dict(state=core.tostate(p, fr.F, fr.o0).tolist(), epoch=fr.t0, p=p.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist()); pr = sp.prep(x); d = 2 * np.degrees(np.arcsin(np.linalg.norm(pr[2] - U, axis=1) / 2)); lim = 30 / 3600 + 5 * s; r = d / lim; date = str(np.datetime64('1970-01-01') + int(np.floor(q + .2 + .5 - 2440587.5)))
        L.append(dict(night=date, converged=bool(conv), largest_move_over_limit=round(float(r.max()), 2), year=round(float(yr(sp.DAYS[r.argmax()])), 1), move_arcsec={str(y): round(float(d[np.argmin(abs(yr(sp.DAYS) - y))] * 3600), 1) for y in (1970, 1990, 2005, 2015, 2026.9)}))
        if r.max() > .5: orb[f'{k}-{date}'] = x
    out[k] = L; w = max(L, key=lambda l: l['largest_move_over_limit']); print(k, 'nights', len(L), '| worst', w, flush=True)
json.dump(out, open(OUT, 'w'), indent=1); json.dump(orb, open(ORB, 'w')); print('orbits passed on', list(orb))
