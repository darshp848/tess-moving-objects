"""Reviewer test 4b: Tisserand value against Jupiter and where Jupiter is. jup.py NO OBS.json"""
import sys, json, numpy as np, cloud, orbfit
from search import orbit, known
no, obsf = sys.argv[1:3]; obs = [tuple(o[:5]) for o in json.load(open(obsf))]; C = cloud.Cloud(no, n=3000, span=80); f = orbfit.fit(C, obs); X, V = C.m.state(f['p'][None]); el = f['el']
aj = 5.2026; T = aj / el['a'] + 2 * np.cos(np.radians(el['i'])) * np.sqrt(el['a'] / aj * (1 - el['e']**2)); jd = 2457000 + C.m.t0; E = known.eph()
J = (E[0, 5].compute(jd) - E[0, 10].compute(jd)) / known.AU; x = X[0]; ang = np.degrees(np.arccos(x @ J / np.linalg.norm(x) / np.linalg.norm(J)))
ob = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(ob), np.sin(ob)], [0, -np.sin(ob), np.cos(ob)]]); lon = lambda v: np.degrees(np.arctan2((R @ v)[1], (R @ v)[0])) % 360; lat = lambda v: np.degrees(np.arcsin((R @ v)[2] / np.linalg.norm(v)))
print(no, el, 'Tisserand (Jupiter) %.3f' % T); print('  at TESS mid-time JD %.1f: |r| %.2f au, sun-centred ecliptic lon %.1f lat %.1f; Jupiter lon %.1f, r %.2f; angle object-Sun-Jupiter %.1f deg; distance to Jupiter %.2f au' % (jd, np.linalg.norm(x), lon(x), lat(x), lon(J), np.linalg.norm(J), ang, np.linalg.norm(x - J)))
P = 2 * np.pi * np.sqrt(el['a']**3) / (2 * np.pi); print('  period %.1f yr (Jupiter 11.86); ratio %.2f; aphelion %.1f au' % (P, P / 11.862, el['a'] * (1 + el['e'])))
