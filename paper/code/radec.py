"""Check each TESS signal against the ground orbit: place of the orbit at the middle of the sector, seen from the Earth's centre (TESS is within 0.003 au of it)."""
import json
import numpy as np
import orbits as o
best = json.load(open('tess_best.json')); fit = json.load(open('orbits_fit.json')); out = {}
for k, b in best.items():
    jd = b['tref'] + 2457000.0; T = np.array([jd - .5, jd, jd + .5]); e = np.array([(o.spk[0, 3].compute(t) + o.spk[3, 399].compute(t)) / o.AU for t in T])
    ra, de = o.predict_many(np.array(fit[k]['state']), dict(jd=T, pos=e)); r, d = np.rad2deg(ra[0]), np.rad2deg(de[0])
    v = np.hypot((r[2] - r[0]) * np.cos(np.deg2rad(d[1])), d[2] - d[0]) * 3600 / 21
    out[k] = [float(r[1] % 360), float(d[1])]; print(k, 'S%d %d-%d' % (b['sector'], b['cam'], b['ccd']), 'RA %.3f Dec %.3f' % tuple(out[k]), 'orbit speed %.2f px/day' % v, '| signal %.2f' % b['rate'], 'z %.1f' % b['z'])
json.dump(out, open('tess_radec.json', 'w'))
