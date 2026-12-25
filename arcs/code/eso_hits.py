"""ESO raw images whose field holds the predicted place (pointing only; gaps between chips not tested)."""
import json, numpy as np, lists; from astropy.time import Time
D = json.load(open('/tmp/w/q/eso_all.json')); FOV = dict(OMEGACAM=(.48, .48), WFI=(.27, .27), VIRCAM=(.75, .6)); out = []; print(len(D), 'rows, errors', sum('error' in q for q in D))
from cand import M
for o in sorted({q['obj'] for q in D}):
    p = lists.path(o); m = Time([r['utc'] for r in p]).mjd; ra0 = np.degrees(np.unwrap(np.radians([float(r['ra']) for r in p]))); de0 = [float(r['dec']) for r in p]; dm = [float(r['dmag']) for r in p]
    for q in D:
        if q['obj'] != o or 'error' in q: continue
        t = float(q['mjd_obs']); r, d = np.interp(t, m, ra0), np.interp(t, m, de0); dx = ((float(q['ra']) - r + 180) % 360 - 180) * np.cos(np.radians(d)); dy = float(q['dec']) - d; F = FOV[q['instrument']]
        if abs(dx) < F[0] and abs(dy) < F[1]: q.update(pra=float(r), pdec=float(d), dx=round(float(dx), 3), dy=round(float(dy), 3), mr=round(M[o]['r'] + float(np.interp(t, m, dm)), 2)); out.append(q)
json.dump(out, open('/tmp/w/q/eso_hits.json', 'w'), indent=0)
for q in sorted(out, key=lambda q: (q['obj'], float(q['mjd_obs']))): print(q['obj'], Time(float(q['mjd_obs']), format='mjd').isot[:19], q['instrument'], q['dp_id'], q['filter_path'][:20], q['exposure'][:6], q['object'][:20], q['prog_id'], 'r=', q['mr'], q['dx'], q['dy'])
