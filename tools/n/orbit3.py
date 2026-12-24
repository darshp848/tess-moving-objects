"""Worker N: orbit of S9 1-1 (313, 693) + S35 2-3 (1375, 540) + S62 2-4 (371, 1676) with session P's code; elements, S62 speed as the two older sectors predict it, places seen from the Earth's centre.
usage: cd /home/user/revp; python /path/tools/n/orbit3.py"""
import sys, json, glob, numpy as np; sys.path[:0] = ['/home/user/revp', '/home/user/revp/tools/p']
import third, lite, ephem
from lite import link
from search import orbit, known
R = '/home/user/tess-moving-objects/results/'
def T(f, m, x, y):
    J = json.load(open(glob.glob(R + f'part-*/{f}' + ('_slow' if m == 'slow' else '') + '.json')[0])); L = lite.Lite(J, m); h = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); t = L.track(h); t.update(h=h, delta=h['delta'], key=(f, m), V=None, known=None); return t
tr = [T('s0009_1_1', 'fast', 313.4, 692.8), T('s0035_2_3', 'fast', 1375.1, 540.1), T('s0062_2_4', 'fast', 371.2, 1676.5)]
pc = lambda z, n=3: np.round(np.percentile(z, [2.5, 50, 97.5]), n).tolist()
def sky(D, P, ts, o): U = np.array([link.model(p, D.F, D.o0, D.t0, ts, o, link.PT[0], link.PP, link.MASS) for p in P]); d = np.linalg.norm(U, axis=2); U = U / d[:, :, None]; return np.degrees(np.arctan2(U[..., 1], U[..., 0])) % 360, np.degrees(np.arcsin(U[..., 2])), d
def elem(D, P, bary):
    k = int(round(D.t0 - link.PT[0])); X = []; V = []; s0 = 0 if bary else 1
    for p in P: u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X.append(D.o0 + u / p[4] - s0 * link.PP[k, 0]); V.append((p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4] - s0 * (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2)
    return orbit.elements(np.array(X), np.array(V))
if __name__ == '__main__':
    q, D, P = third.cloud(tr[:2]); t = tr[2]; t0, t1 = t['line']['start'], t['line']['stop']; ts = np.array([t0, (t0 + t1) / 2 - .5, (t0 + t1) / 2, (t0 + t1) / 2 + .5, t1]); ra, de, d = sky(D, P, ts, ephem.tess(ts)); c = np.cos(np.radians(de[:, 2])); s = (t1 - t0)
    print('S62 from S9 + S35: whole-sector speed "/day RA', pc((ra[:, 4] - ra[:, 0]) * c * 3600 / s, 2), 'Dec', pc((de[:, 4] - de[:, 0]) * 3600 / s, 2), '| one day at the middle RA', pc((ra[:, 3] - ra[:, 1]) * c * 3600, 2), 'Dec', pc((de[:, 3] - de[:, 1]) * 3600, 2), '| found', t['line']['rate_ra'], t['line']['rate_dec'])
    q, D, P = third.cloud(tr); print({k: (round(float(v), 4) if np.ndim(v) == 0 and not isinstance(v, (str, bool)) else None) for k, v in q.items() if k in ('chi2', 'dof', 'prob', 'r', 'sigma_r', 't0')}, len(P), 'orbits')
    for nm, b in (('heliocentric', 0), ('barycentric (Sun mass only)', 1)):
        E = elem(D, P, b); print(nm, {k: pc(E[k]) for k in ('a', 'e', 'i', 'node', 'peri', 'q')}, 'bound', float(np.mean(E['e'] < 1)))
    E = elem(D, P, 0)
    jd = np.array([2457800.5, 2458150.5, 2458556.043, 2458900.5, 2459267.483, 2459650.5, 2460001.303, 2460380.5, 2460740.5, 2461100.5, 2461398.5, 2461430.5, 2461490.5]); k = [int(round(j - link.PT[0])) for j in jd]; ear = known.bodies(jd); print('bodies', np.shape(ear), 'PP', np.shape(link.PP))
    import astropy.time as at, astropy.coordinates as ac; o = ac.get_body_barycentric('earth', at.Time(jd, format='jd', scale='tdb')).xyz.to('au').value.T; ra, de, d = sky(D, P, jd, o)
    for i, j in enumerate(jd): c = np.cos(np.radians(np.median(de[:, i]))); print(at.Time(j, format='jd').iso[:16], f'JD {j:.3f} RA {np.median(ra[:, i]):.4f} Dec {np.median(de[:, i]):+.4f} +- {np.std(ra[:, i]) * c * 3600:.1f}" {np.std(de[:, i]) * 3600:.1f}"')
