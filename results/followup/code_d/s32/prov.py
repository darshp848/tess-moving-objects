"""Provisional two-sector orbit, until worker D's joint fit on the images is there: Sector 32 cloud plus three places of the Sector 5 peak
(start, middle and end of the peak's curved track, 8 arcsec each), moved from TESS to the middle of the Earth at the distance of the cloud."""
import run, json, pickle, numpy as np
from zs import D0, f, known, orbit
import refit
h, S = pickle.load(open(D0 / 'orbit32.pkl', 'rb')); p = [q for q in json.load(open('/tmp/s5.json'))['peaks']['fwd'] if abs(q['x'] - 758.9) < 1][0]; fr = known.field(5, 1, 2); w = known.wcs_of(fr); tm = p.get('tref', (fr['t0'] + fr['t1']) / 2); print('S5 middle', tm, fr['t0'], fr['t1'], 'S32 middle', S['t0']); ob = known.tess(5); obs = []
for t, xy in ((fr['t0'], p['ends'][0]), (tm, (p['x'], p['y'])), (fr['t1'], p['ends'][1])):
    d = t - tm; ra, de = w.all_pix2world([xy], 0)[0]; jd = t + 2457000; e = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU; X = known.sky2unit(ra, de) * 19.2 + ob(t) - e; r, z = known.unit2sky(X / np.linalg.norm(X)); obs.append((t + 56999.5 - 69.2 / 86400, None, float(r), float(z), 8.)); print(d, ra, de, obs[-1])
S2 = refit.fit(S, obs, steps=2500); pickle.dump((h, S2), open(D0 / 'orbitP.pkl', 'wb'))
