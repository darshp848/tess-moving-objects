# check of the whole chain on a known comet in the same field: TESS track -> orbit cloud -> DECam place, against JPL
from orb import *; import archives as A; from astropy.time import Time
F = Small('/home/user/work/lead/data/small/s0003_1_3', 'fast'); PK = json.load(open('/home/user/work/lead/data/small/s0003_1_3/peaks_fast_fwd.json'))
K = json.load(open('/home/user/tess-moving-objects/results/part-c/s0003_1_3_known.json'))['fwd']
print([(k['id'], round(k['z'], 1), [(o['name'], o['V'], o['r']) for o in k['objects']]) for k in K])
for k in K:
    o = [o for o in k['objects'] if o['cls'] == 'MATCH']
    if not o: continue
    h = min((h for t in PK.values() for h in t['hits']), key=lambda h: np.hypot(h['x'] - k['x'], h['y'] - k['y'])); t = convert(F, h)
    D, P, el = cloud(t, 1500); name = 'DES=C/2012 F3;CAP' if 'F3' in o[0]['name'] else o[0]['name']
    for d in ('2018-09-22T06:27:24', '2018-10-04T06:00:00', '2018-10-19T05:41:43'):
        m = Time(d).mjd
        try: j = A.jpl_radec(name, [m], '807')[0]
        except Exception as e: print(name, str(e)[:200]); break
        s = sky(D, P, [m], 'decam')[:, 0]; cd = np.cos(np.radians(j[1])); q = (s - j[:2]) * 3600 * [cd, 1]; r = o[0]['r']; w = (abs(el[:, 1] - r) < .4)
        print(o[0]['name'], 'r', r, 'z', round(h['z'], 1), d, 'cloud minus JPL: all', q.mean(0).round(1), q.std(0).round(1), 'orbits at true r', w.sum(), q[w].mean(0).round(1), q[w].std(0).round(1), 'nearest', np.hypot(*q.T).min().round(1))
