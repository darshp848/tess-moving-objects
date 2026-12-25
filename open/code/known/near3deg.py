"""All distant catalogue orbits (perihelion over 4 au, or a over 5.5 au) within 3 deg of each signal at mid-sector, seen from TESS, with rate and direction. near3deg.py KNOWNDIR d64.json -> near3.json
Needs known.py of worker D (tools/d on branch known-desk) and its built files."""
import sys, json, os; sys.path.insert(0, sys.argv[1] + '/d'); from known import *
K = Known(sys.argv[1]); out = {}
for d in json.load(open(sys.argv[2])):
    tr = Track(d); p = tr.f([tr.tm])[0]; o = K.look(tr.tm, K.dist); s = ang(o[:, :3], p); i = np.flatnonzero((s < 3) & (o[:, 3] > 0)); I = K.dist[i]; ra, pa = motion(K.look(tr.tm - 1, I)[:, :3], K.look(tr.tm + 1, I)[:, :3], 2.); V = K.mag(o[i], I, tr.tm); L = []
    for n in np.argsort(s[i]):
        dp = abs((pa[n] - tr.pa + 180) % 360 - 180); L.append(dict(name=str(K.z['name'][I[n]]), sep_arcmin=round(float(s[i[n]] * 60), 1), rate_px=round(float(ra[n]), 2), pa=round(float(pa[n]), 1), V=round(float(V[n]), 1), r=round(float(o[i[n], 4]), 1), U=str(K.z['U'][I[n]]), arc=str(K.z['arc'][I[n]]), like_motion=bool(abs(ra[n] / tr.rate - 1) < .15 and dp < 10)))
    out[tr.id] = dict(rate_px=round(float(tr.rate), 2), pa=round(float(tr.pa), 1), n_within_3deg=len(L), nearest=L[:3], like_motion=[x for x in L if x['like_motion'] and not x['V'] > 24][:5]); print(tr.id, len(L), out[tr.id]['nearest'][:1], out[tr.id]['like_motion'][:2], flush=True)
json.dump(out, open(sys.argv[1] + '/near3.json', 'w'))
