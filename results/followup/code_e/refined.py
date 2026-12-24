"""Adds to predictions_e.json the places given by the fits to ground images + TESS."""
import json, datetime, numpy as np, nbody, cloud as c
from search import known, orbit
F = '/home/user/tess-moving-objects/results/followup/predictions_e.json'; J = json.load(open(F)); J['refined_utc'] = datetime.datetime.utcnow().isoformat(timespec='seconds'); D = '/root/work/fu13/'
J['refined_rule'] = 'From the orbit of DECam positions plus the first TESS sector. Test: S/N along this path (offset grid of 1.5 px, or the listed errors if larger) against at least 200 shifted copies; pass = p < 0.01. No blind search needed. x, y at btjd, vx, vy in px/day.'
for k, o, T, st in (('p1', 'p1obs4', [(27, 1, 4), (67, 1, 4), (67, 1, 3), (94, 1, 3), (94, 1, 4)], 'confirmed from the ground'), ('p2', 'p2obs5', [(27, 1, 4), (67, 1, 3), (67, 1, 4), (94, 1, 3), (94, 1, 4)], 'confirmed from the ground'), ('p3', 'p3obs3', [(27, 1, 1), (27, 1, 4), (67, 1, 1), (67, 1, 2), (94, 1, 1), (94, 1, 2)], 'three DECam nights on one orbit; no unused image tested'), ('p4', 'p4obs', [(38, 1, 3), (39, 1, 4)], 'one DECam night only')):
    f = nbody.nfit(k, json.load(open(D + o + '.json'))); p = nbody.draws(f, 600); S = orbit.pack(f['fr'], p, np.zeros(len(p))); R = []
    for t in T:
        h = known.field(*t); w = known.wcs_of(h); m = (h['t0'] + h['t1']) / 2; E = known.tess(t[0]); O = orbit.Orbits(S['bary'], S['jd'], S['jd'].min() - 3, m + 2457016); ts = np.linspace(h['t0'] + .1, h['t1'] - .1, 7); xy = lambda a: np.array(known.sky2pix(w, *known.unit2sky(O.seen(a + 2457000, E(a))[0])))
        P = xy(m); on = (P[0] > 0) & (P[0] < 2047) & (P[1] > 0) & (P[1] < 2047)
        if on.mean() < .05: print(k, t, 'share', on.mean(), 'median', np.nanmedian(P, 1).round(0) if np.isfinite(P).any() else None); continue
        v = xy(m + .5) - xy(m - .5); q = lambda a: [round(float(b), 1) for b in np.nanpercentile(a, [2.5, 16, 50, 84, 97.5])]; r = dict(sector=t[0], cam=t[1], ccd=t[2], btjd=round(m, 3), share_on_ccd=round(float(on.mean()), 3), x=q(P[0]), y=q(P[1]), vx=q(v[0]), vy=q(v[1]), best_path=[[round(float(a), 2), *[round(float(b), 1) for b in xy(a)[:, 0]]] for a in ts]); R.append(r); print(k, json.dumps(r))
    J['peaks'][k]['refined'] = dict(status=st, ground_positions=json.load(open(D + o + '.json')), chi2=round(f['chi'], 2), elements={a: round(v, 4) for a, v in f['el'].items()}, bary_state_icrf_au_au_per_day=[float(z) for z in S['bary'][0]], state_jd_tdb=float(S['jd'][0]), boxes=R)
json.dump(J, open(F, 'w'), indent=1)
