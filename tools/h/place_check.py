"""JPL objects (sbdb_query answer: a >= 15 au) near a TESS peak on its date, two-body motion, seen from Earth's mean place.  python place_check.py JPL.json RA DEC JD [RA DEC JD ...]"""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); f = J['fields']; D = [r for r in (dict(zip(f, r)) for r in J['data']) if all(r[k] for k in ('a', 'e', 'i', 'om', 'w', 'ma', 'epoch')) and float(r['e']) < 1]
g = lambda k: np.array([float(r[k]) for r in D]); a, e, i, om, w, M0, ep = [g(k) for k in ('a', 'e', 'i', 'om', 'w', 'ma', 'epoch')]; i, om, w = map(np.radians, (i, om, w)); c, s = np.cos, np.sin; eps = np.radians(23.43928)
def pos(jd):
    M = np.radians(M0 + (jd - ep) * 0.9856076686 / a**1.5); M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + .5 * np.sign(M) * e
    for _ in range(80): E = E - (E - e * s(E) - M) / (1 - e * c(E))
    x, y = a * (c(E) - e), a * np.sqrt(1 - e * e) * s(E)
    return np.array([(c(om) * c(w) - s(om) * s(w) * c(i)) * x + (-c(om) * s(w) - s(om) * c(w) * c(i)) * y, (s(om) * c(w) + c(om) * s(w) * c(i)) * x + (-s(om) * s(w) + c(om) * c(w) * c(i)) * y, s(w) * s(i) * x + c(w) * s(i) * y])
print(len(D), 'objects'); T = np.array(list(map(float, sys.argv[2:]))).reshape(-1, 3); S = []
for ra, de, jd in T:
    n = jd - 2451545; gg = np.radians(357.528 + .9856003 * n); L = np.radians(280.46 + .9856474 * n + 1.915 * s(gg) + .02 * s(2 * gg)) + np.pi; R = 1.00014 - .01671 * c(gg); P = pos(jd) - np.array([R * c(L), R * s(L), 0])[:, None]; d = np.linalg.norm(P, axis=0); P = P / d
    r, q = np.radians([ra, de]); u = np.array([c(q) * c(r), c(q) * s(r), s(q)]); u = np.array([u[0], u[1] * c(eps) + u[2] * s(eps), -u[1] * s(eps) + u[2] * c(eps)]); S.append(np.degrees(np.arccos(np.clip(u @ P, -1, 1))))
    o = np.argsort(S[-1])[:5]; print(jd, [(D[k]['full_name'].strip(), round(float(S[-1][k]), 2), 'au %.1f' % d[k], 'i', D[k]['i'], 'arc', D[k]['data_arc']) for k in o])
m = np.max(S, 0); o = np.argsort(m)[:6]; print('largest distance on all dates:', [(D[k]['full_name'].strip(), round(float(m[k]), 2), 'a', D[k]['a'], 'i', D[k]['i'], 'U', D[k]['condition_code'], 'arc', D[k]['data_arc']) for k in o])
