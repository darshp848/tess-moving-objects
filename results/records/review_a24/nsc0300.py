"""Outside reviewer: NSC0300 (Giorgi list in supp.json) has nearly the plane and size of the A24 orbit. Is it the same object?
Two-body place of NSC0300 (elements taken as heliocentric ecliptic J2000) against my n-body orbit A, geocentre. nsc0300.py x DE440s.bsp SUPP.json"""
import sys, json, numpy as np
import own_orbit as oo; oo.EP = 2458339.5
from astropy.time import Time
K = oo.K; AU = oo.AU; kg = 0.01720209895
xA = np.array(json.load(open('orb_a24.json'))['A']['state']); o = [q for q in json.load(open(sys.argv[3])) if q['name'] == 'NSC0300'][0]; print({k: v for k, v in o.items() if not isinstance(v, (list, dict))})
a, e, inc, node, peri, M0, ep = [float(o[k]) for k in ('a', 'e', 'i', 'node', 'peri', 'M', 'epoch')]
def place(jd, g):
    M = np.radians(M0) + kg / a ** 1.5 * (jd - ep); E = M
    for _ in range(80): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    xp = a * (np.cos(E) - e); yp = a * np.sqrt(1 - e * e) * np.sin(E); w, O, i = np.radians(peri), np.radians(node), np.radians(inc)
    x = (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i)) * xp + (-np.sin(w) * np.cos(O) - np.cos(w) * np.sin(O) * np.cos(i)) * yp
    y = (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i)) * xp + (-np.sin(w) * np.sin(O) + np.cos(w) * np.cos(O) * np.cos(i)) * yp
    z = np.sin(w) * np.sin(i) * xp + np.cos(w) * np.sin(i) * yp; ob = np.radians(23.4392911); y, z = y * np.cos(ob) - z * np.sin(ob), y * np.sin(ob) + z * np.cos(ob)
    X = np.array([x, y, z]) + K[0, 10].compute(jd) / AU - g; d = np.linalg.norm(X); return np.degrees(np.arctan2(X[1], X[0])) % 360, np.degrees(np.arcsin(X[2] / d)), d, np.hypot(xp, yp)
for d in ['2014-07-18', '2016-09-22', '2017-03-27', '2017-09-27', '2018-09-15', '2020-11-25', '2023-07-17']:
    jd, g = oo.earth_site(Time(d).mjd, None); s = oo.sky(xA, [(jd, g)])[0]; r, dc, dist, rh = place(jd, g)
    sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(dc)) * np.sin(np.radians(s[1])) + np.cos(np.radians(dc)) * np.cos(np.radians(s[1])) * np.cos(np.radians(r - s[0])), -1, 1)))
    print('%s A24 RA %.3f Dec %+.3f delta %.2f | NSC0300 RA %.3f Dec %+.3f delta %.2f r %.2f | apart %.1f deg' % (d, s[0], s[1], s[2], r, dc, dist, rh, sep))
