"""Check unmatched peaks against reported orbits added since the desk's supp.json was built.

  python tools/k/newreports.py KNOWN_DATADIR supp_new.json
"""
import json, sys, numpy as np
from desk import *
from kernels import elements_to_state, K2

if __name__ == '__main__':
    K = Known(sys.argv[1]); R = json.load(open(sys.argv[2])); g = lambda k: np.array([float(r[k] or 0) for r in R])
    a, e = g('a'), g('e'); M = (np.radians(g('M')) + np.pi) % (2 * np.pi) - np.pi
    Y = elements_to_state(a * (1 - e), e, np.radians(g('i')), np.radians(g('node')), np.radians(g('peri')), M / np.sqrt(K2) * a**1.5)
    K.__dict__['supp'] = ([(y, r['epoch'] if r['M'] is not None else None) for y, r in zip(Y, R)], np.array([2. if r['M'] is not None else 180. for r in R]), g('H'), R)
    K.dist = K.dist[:1]        # the slide of catalog orbits is not wanted here
    peaks, _ = collect(); C = json.loads((OUT / 'checks.json').read_text()); hits = []; n = 0
    for (f, m), L in peaks.items():
        for h in L:
            c = C.get(key(f, m, h))
            if not h.get('good') or not c or (c['cands'] and c['cands'][0]['sure'] == 'match'): continue
            tr = Track(track(f, h)); P = tr.f([tr.tm])[0]; n += 1
            for o in K.weak(tr, P, set()):
                if o['cls'] != 'REPORTED' or o['V'] > 24: continue
                hits.append(dict(peak=key(f, m, h), z=h['z'], name=o['name'], off_px=o['off_px'], shift=o['shift_deg'], anomaly=o['anomaly_known']))
    (OUT / 'newreports.json').write_text(json.dumps(dict(made=now(), orbits=[r['name'] for r in R], peaks_checked=n, hits=hits), indent=1))
    print('checked', n, 'hits', len(hits)); [print(v) for v in hits if v['off_px'] < 3]
