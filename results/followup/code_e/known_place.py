"""Orbit from ground positions + TESS, then distance on the sky to every known distant orbit on several dates (seen from Earth), in units of the predicted error.
known_place.py PEAK obs.json ; obs.json: list of [mjd_mid, ra, dec, sigma_arcsec, name]"""
import sys, json, pickle, numpy as np, cloud as c, link_ground as l, follow_pair as F
from search import known, orbit
def get(k, obs, seed=None):
    S, im = pickle.load(open(l.D + k + '.pkl', 'rb')); o = [x[:3] for x in obs]; sg = np.array([x[3] for x in obs]); j = seed if seed is not None else S['p'][np.random.default_rng(0).choice(len(S['p']), 60, replace=False)]
    p0, ch, el, g, C, r = F.fitset(k, o, j, sg); return p0, ch, el, g, C, r
if __name__ == '__main__':
    k = sys.argv[1]; obs = json.load(open(sys.argv[2])); p0, ch, el, g, C, r = get(k, obs); print('chi2 %.2f for %d ground numbers + TESS' % (ch, 2 * len(obs)), {a: round(v, 3) for a, v in el.items()}); print('residuals (arcsec)', r.round(2).tolist())
    X = np.random.default_rng(1).multivariate_normal(p0, C, 400); E = orbit.elements(*g.state(X)); print('spread', {a: [round(float(q), 2) for q in np.nanpercentile(E[a], [16, 84])] for a in E})
    z = np.load('/root/work/kd/objects.npz'); D = np.load('/root/work/kd/states.npy', mmap_mode='r'); d = np.flatnonzero((z['a'] > 6) | (z['a'] < 0)); T = [2458672, 2459400, 2460130, 2460500, 2460850, 2461200, 2461320]; P, S = F.places(k, g, p0, C, [t - 2400000.5 for t in T]); tot = []
    for t, (ra, de) in zip(T, P):
        n = int(np.argmin(abs(z['tj'] - t))); Y = np.array(D[n][d], float); dt = t - z['tj'][n]; q = Y[:, :3] + Y[:, 3:] * dt - orbit.GM * Y[:, :3] / np.linalg.norm(Y[:, :3], axis=1)[:, None]**3 * dt**2 / 2
        o = known.eph()[0, 3].compute(t) / known.AU + known.eph()[3, 399].compute(t) / known.AU - known.sun_state(t)[0][0]; v = q - o; v = v - Y[:, 3:] * (np.linalg.norm(v, axis=1) / orbit.C)[:, None]; R, Q = known.unit2sky((v / np.linalg.norm(v, axis=1)[:, None]).T); cd = np.cos(np.radians(de[0])); w = lambda a: (a - ra[0] + 180) % 360 - 180
        A = np.cov(np.array([w(ra) * cd, de - de[0]])) + np.eye(2) * (5 / 3600)**2; x = np.array([w(R) * cd, Q - de[0]]); s = np.sqrt(np.einsum('in,ij,jn->n', x, np.linalg.inv(A), x)); b = np.hypot(*x); m = np.argsort(s)[:5]; W = np.sqrt(np.linalg.eigvalsh(A))
        print('JD %d RA %.4f Dec %.4f errors %.0f x %.0f arcsec' % (t, ra[0], de[0], W[1] * 3600, W[0] * 3600)); [print('     %.1f sigma, %.2f deg' % (s[i], b[i]), z['name'][d[i]], 'a %.1f e %.2f U %s arc %s r %.1f' % (z['a'][d[i]], z['e'][d[i]], z['U'][d[i]], z['arc'][d[i]], np.linalg.norm(q[i]))) for i in m if s[i] < 60 or i == m[0]]
