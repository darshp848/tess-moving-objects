import sys, json, numpy as np, os; sys.path.insert(0, '/home/user/data/fu/review_s6/code'); sys.dont_write_bytecode = True
from rorb import *
import warnings; warnings.filterwarnings('ignore')
F = json.load(open(sys.argv[1])); st = np.array(F['state']); ep = F['epoch']; cov = np.array(F['cov'])
print('elements', {k: round(float(v), 4) for k, v in elements(st, ep).items()})
rng = np.random.default_rng(1); L = np.linalg.cholesky(cov); samp = [st + L @ rng.standard_normal(6) for _ in range(40)]
els = np.array([[elements(s, ep)[k] for k in ('a', 'e', 'i', 'node', 'peri', 'q', 'r')] for s in samp]); print('1-sigma a e i node peri q r', els.std(0).round(5))
t0, t1 = 2455100., 2461500.
orbs = [Orbit(s, ep, t0, t1) for s in [st] + samp]
json.dump(dict(el=elements(st, ep)), open('/home/user/data/fu/review_s6/misc/el.json', 'w'))
# TESS
T = np.load('/home/user/data/tess.npy')
sys.path.insert(0, '/home/user/tess-moving-objects'); os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
from search import known as LK
for sec, cam, ccd, meas in ((6, 1, 4, (959.9, 1071.9)), (33, 1, 3, (1412.2, 168.7))):
    fd = LK.field(sec, cam, ccd); w = LK.wcs_of(fd); tm = (fd['t0'] + fd['t1']) / 2 + 2457000
    def pix(o, t):
        ob = np.array([np.interp(t, T[:, 0], T[:, k]) for k in (1, 2, 3)]); ra, de, rho = o.radec(t, ob); x, y = LK.sky2pix(w, ra, de); return float(x[0]), float(y[0]), ra, de
    P = np.array([pix(o, tm)[:2] for o in orbs]); a, b = pix(orbs[0], tm - 1), pix(orbs[0], tm + 1)
    print('S', sec, cam, ccd, 'mid BTJD', round(tm - 2457000, 3), 'predicted px', P[0].round(2), 'scatter (1 sigma)', P[1:].std(0).round(2), 'rate px/day', round((b[0] - a[0]) / 2, 2), round((b[1] - a[1]) / 2, 2), 'measured', meas, 'diff', (P[0] - meas).round(2), 'RA Dec', round(pix(orbs[0], tm)[2], 5), round(pix(orbs[0], tm)[3], 5))
# geocentric places
for d in ('2019-12-24', '2026-12-25', '2027-01-15'):
    jd, ob = observer(Time(d).mjd, 'geo'); R = np.array([o.radec(jd, ob)[:2] for o in orbs]); print(d, 'geocentric', R[0].round(5), 'scatter arcsec', (R[1:].std(0) * 3600 * [np.cos(np.radians(R[0, 1])), 1]).round(2))
# yearly places for known-object check and r
out = []
for d in ('2010-06-01','2012-01-15','2014-01-15','2016-01-15','2018-12-25', '2019-01-11.11', '2020-01-15', '2021-01-15', '2022-01-15', '2022-02-15', '2023-02-01', '2024-02-01', '2025-02-15', '2025-12-19.47', '2026-03-01', '2026-12-23'):
    dd = d.split('.'); m = Time(dd[0]).mjd + (float('0.' + dd[1]) if len(dd) > 1 else 0); jd, ob = observer(m, 'geo'); R = np.array([o.radec(jd, ob) for o in orbs]); hr = np.linalg.norm(orbs[0].pos(jd) - body(10, jd)); out.append((d, m, R[0, 0], R[0, 1], R[0, 2], hr))
    print(d, 'RA Dec', R[0, :2].round(5), 'delta', round(R[0, 2], 3), 'r', round(hr, 3), 'scatter arcsec', (R[1:, :2].std(0) * 3600 * [np.cos(np.radians(R[0, 1])), 1]).round(2))
json.dump(out, open('/home/user/data/fu/review_s6/misc/places.json', 'w'))
