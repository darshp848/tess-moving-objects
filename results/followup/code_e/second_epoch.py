"""Where other TESS sectors should show each peak. second_epoch.py out.json SECTOR..."""
import sys, json, numpy as np, time
import cloud as c
from search import orbit, known
out = {}; sec = [int(s) for s in sys.argv[2:]]
for k in c.PEAKS:
    S, h = c.load(k, n=4000, V=h_V if (h_V := {'p1': 22.18, 'p2': 22.15, 'p3': 22.45, 'p4': 22.23}[k]) else None); e = S['el']; o = (e['e'] < .6) & (e['i'] < 60)
    sub = {a: (v[o] if isinstance(v, np.ndarray) and len(v) == len(o) else v) for a, v in S.items()}; sub['el'] = {a: v[o] for a, v in e.items()}
    print(k, h['id'], 'share with e<0.6 and i<60: %.2f' % o.mean(), flush=True); r = {}
    for nm, q in (('all_bound', S), ('e_lt_0.6_i_lt_60', sub)):
        r[nm] = orbit.predict(q, sectors=sec, log=lambda *a, **b: None)
        for z in r[nm]: print('  ', nm, {a: z[a] for a in ('sector', 'cam', 'ccd', 'frac', 'frac_any', 'x', 'y', 'rate', 'V', 'len_deg', 'wid_px')}, flush=True)
    out[k] = dict(id=h['id'], share_ordinary=round(float(o.mean()), 3), r=c.pc(e['r']), i=c.pc(e['i']), r_ordinary=c.pc(e['r'][o]), i_ordinary=c.pc(e['i'][o]), sectors=r)
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
