"""Reviewer, C54: (a) motion of the CFHT source over the six clear images, from the session's own measured places (look6.txt), against the predicted motion and a fixed star;
(b) orbit through the S6 track, the ZTF places and the CFHT place (no S33): where it puts the object for TESS at the three S33 rows; the same without CFHT.
c54.py S_DIR"""
import sys, re, json, numpy as np, cloud, orbfit
from search import orbit, known
S = sys.argv[1]; T = {'2246747': 58199.2862, '2246748': 58199.2874, '2246749': 58199.2885, '2246750': 58199.2897, '2246751': 58199.2909, '2246752': 58199.2921}; P = {'2246747': (97.372631, 0.184556), '2246752': (97.372634, 0.184601)}; R = []
for l in open(S + '/work/c54/look6.txt'):
    m = re.search(r"'obs': '(\d+)'.*'ra': ([\d.]+), 'dec': ([\d.]+).*'err': \[([\d.]+)\], 'ok': True", l)
    if m: R.append((T[m[1]], float(m[2]), float(m[3]), float(m[4])))
R = np.array(R); t = (R[:, 0] - R[:, 0].mean()) * 1440; x = (R[:, 1] - R[:, 1].mean()) * 3600; y = (R[:, 2] - R[:, 2].mean()) * 3600; e = R[:, 3]; w = 1 / e**2
def slope(v): s = (w * t * v).sum() / (w * t * t).sum(); return s, 1 / np.sqrt((w * t * t).sum())
dt = (T['2246752'] - T['2246747']) * 1440; px = (P['2246752'][0] - P['2246747'][0]) * 3600 / dt; py = (P['2246752'][1] - P['2246747'][1]) * 3600 / dt
for name, v, p in (('east', x, px), ('north', y, py)): s, se = slope(v); print('CFHT source, %d images over %.1f min: motion %s %.3f +- %.3f arcsec in the span; predicted %.3f; fixed star 0. From a fixed star %.1f sigma, from the prediction %.1f sigma' % (len(R), dt, name, s * dt, se * dt, p * dt, s / se, (s - p) / se))
ob = json.load(open(S + '/work/c54/obs_all.json')); g = [tuple(o) for o in ob if isinstance(o[4], str)]; t33 = [o for o in ob if not isinstance(o[4], str)]; C = cloud.Cloud('C54', n=3000, span=80); O33 = known.tess(33)
for name, obs in (('S6 + ZTF + CFHT', g), ('S6 + ZTF only', [o for o in g if o[4] == 'ztf'])):
    f = orbfit.fit(C, obs); Pd = orbfit.draws(f, 300); Sx = orbit.pack(C.fr, Pd, np.zeros(len(Pd))); jd = [cloud.tdb(o[0]) for o in t33]; Q = orbit.Orbits(Sx['bary'], Sx['jd'], min(Sx['jd'].min(), cloud.tdb(58199.)) - 5, max(jd) + 5, h=2.); out = []
    for o, j in zip(t33, jd):
        ra, de = known.unit2sky(Q.seen(j, O33(j - 2457000))[0]); d = np.c_[((ra - o[1] + 180) % 360 - 180) * np.cos(np.radians(o[2])) * 3600, (de - o[2]) * 3600]; out.append('%.1f E %.1f N (1 sigma %.0f x %.0f)' % (d[0, 0], d[0, 1], *np.sqrt(np.linalg.eigvalsh(np.cov(d.T)))[::-1]))
    print(name, ': chi2 %.1f p %.2f' % (f['chi'], f['prob']), f['el'], '\n   orbit minus S33 rows:', '; '.join(out))
    if name.endswith('only'):
        c = [o for o in g if o[4] == 'cfht'][0]; wq = orbfit.where(f, [c[0]], ['cfht'], n=400)[0]; print('   CFHT source minus this orbit: %.1f E %.1f N arcsec (1 sigma %.1f x %.1f)' % ((c[1] - wq[0]) * np.cos(np.radians(c[2])) * 3600, (c[2] - wq[1]) * 3600, wq[2], wq[3]))
tr = C.o; print('S6 signal:', tr['name'], 'z %.1f V %.2f' % (tr['z'], tr['V']))
