"""Which DR11 chips of the Legacy Surveys viewer hold P4 on the dates of the archive list? Asks once per night with the place of that night. -> S/q/l4_view.json"""
import os, json, numpy as np, lists4 as l, imgs
d = json.load(open(l.S + '/q/l4_cadc.json')); M = sorted({round(float(q['time_bounds_lower']) - .1) for q in d if q['collection'] == 'NOAO' and q['instrument_name'] == 'decam'}); extra = [float(x) for x in os.environ.get('EXTRA', '').split()]; out = []; done = []
for n in M + extra:
    m = np.mean([float(q['time_bounds_lower']) for q in d if q['collection'] == 'NOAO' and round(float(q['time_bounds_lower']) - .1) == n] or [n]); ra, de = l.places([m + 2400000.5], 'W84')
    try: L = imgs.listing(ra[0], de[0])
    except Exception as x: print(n, repr(x)[:100]); continue
    done += [(q[0], q[1], q[2], q[3]) for q in L]
    for c, b, t, s in L:
        if abs(t - m) < 1.5:
            a, e = l.places([t + 2400000.5 + s / 172800], 'W84'); out.append(dict(chip=c, band=b, mjd=t, exp=s, ra=float(a[0]), dec=float(e[0]))); print(c, b, t, s, '%.5f %.5f' % (a[0], e[0]), flush=True)
    json.dump(dict(hold=out, all=sorted(set(done))), open(l.S + '/q/l4_view.json', 'w'))
