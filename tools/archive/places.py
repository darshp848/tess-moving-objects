"""Predicted places with 1-sigma ellipse. python places.py ORBIT.json 'UTC middle' SITE [...]  (pairs)"""
import sys, json, numpy as np, eph, fit
from astropy.time import Time
def places(o, L, n=600):
    q = fit.draw(np.array(o['state']), np.array(o['cov']), n); J = np.array([Time(d).jd if isinstance(d, str) else d for d, _ in L]); F = eph.integrate(q, o['epoch'], J.min(), J.max()); out = []
    for j, (_, s) in zip(J, L):
        ra, de = eph.sky(F, [j], s); r1, d1 = eph.sky(F, [j + .02], s); r, d, c = eph.cov(ra[:, 0], de[:, 0]); v, U = np.linalg.eigh(c); cd = np.cos(np.radians(de[0, 0]))
        out.append(dict(jd=float(j), site=s, ra=float(ra[0, 0]), dec=float(de[0, 0]), cov=c.tolist(), axes=np.sqrt(v[::-1]).tolist(), pa=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180), rateE=float((r1[0, 0] - ra[0, 0]) * cd * 3600 / .48), rateN=float((d1[0, 0] - de[0, 0]) * 3600 / .48)))
    return out
if __name__ == '__main__':
    a = sys.argv[2:]; L = list(zip(a[::2], a[1::2]))
    for (d, s), p in zip(L, places(json.load(open(sys.argv[1])), L)): print(f"{d} {s} RA {p['ra']:.5f} Dec {p['dec']:+.5f}  1 sigma {p['axes'][0]:.2f} x {p['axes'][1]:.2f}\" PA {p['pa']:.0f}  motion {p['rateE']:+.2f} E {p['rateN']:+.2f} N \"/h")
