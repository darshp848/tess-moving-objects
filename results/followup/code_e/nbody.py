"""Full fit: Sun and 8 planets (DE440), TESS points (12 arcsec) or none, ground points. nbody.py PEAK obs.json [notess]"""
import sys, json, numpy as np, cloud as c, link_ground as l, follow_pair as F
from known_place import get
from search import known, orbit
ST = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-4, 1e-7])
CODES = dict(F51=(20.7072, -156.2558, 3055.), F52=(20.7071, -156.2561, 3055.), I41=(33.3563, -116.8650, 1712.), T05=(20.7075, -156.2569, 3055.), T08=(19.5362, -155.5763, 3397.), G96=(32.4429, -110.7893, 2789.), W84=(-30.16606, -70.81489, 2215.), T14=(19.8252, -155.4688, 4204.))
def code(k):
    import archives as A
    A.SITES[k] = CODES[k]
    def f(jd): m = jd - 2400000.5 - 69.184 / 86400; return known.eph()[0, 3].compute(jd) / known.AU + known.eph()[3, 399].compute(jd) / known.AU + A.topo(k, (float(m),))[0]
    return f
def place_of(o): return code(o[5]) if len(o) > 5 else l.site
def tdb(m): return m + 2400000.5 + 69.184 / 86400
def nfit(k, obs, tess=True, p0=None, prior=.5):
    n, x, s = l.ALL[k]; t, h = c.track(n, x); g = c.M(s, t); O = known.tess(s); ts = g.t0 + g.dt; p = get(k, obs)[0] if p0 is None else p0.copy(); fr = {a: getattr(g, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}
    U = np.array([known.sky2unit(o[1], o[2]) for o in obs]); jd = [tdb(o[0]) for o in obs]; sg = np.array([o[3] for o in obs]) / 206264.806; sites = [place_of(o)(j) for o, j in zip(obs, jd)]; lo, hi = min(jd + [2457000 + ts[0]]) - 5, max(jd + [2457000 + ts[-1]]) + 5
    Tu = np.array([known.sky2unit(a, b) for a, b in zip(t['ra'], t['dec'])])
    def res(P):
        S = orbit.pack(fr, P, np.zeros(len(P))); Q = orbit.Orbits(S['bary'], S['jd'], lo, hi, h=1.); R = []
        def add(u0, d, sig):
            e = np.cross([0, 0, 1.], u0); e /= np.linalg.norm(e); q = np.cross(u0, e); z = u0 @ d; R.append(e @ d / z / sig); R.append(q @ d / z / sig)
        for j, u, a, o in zip(jd, U, sg, sites): add(u, Q.seen(j, o)[0], a)
        if tess:
            for a, u in zip(ts, Tu): add(u, Q.seen(a + 2457000, O(a))[0], c.SIG / 206264.806)
        X, V = g.state(P); R.append(prior * P[:, 5] * np.exp(P[:, 4]) / np.sqrt(2 * l.GM / np.linalg.norm(X, axis=1))); return np.array(R).T
    lam = 1e-4; best = None
    for it in range(12):
        r = res(np.r_[p[None], p[None] + np.diag(ST), p[None] - np.diag(ST)]); q = r[0] @ r[0]; J = ((r[1:7] - r[7:]) / 2 / ST[:, None]).T; A = J.T @ J; dp = -np.linalg.solve(A + lam * np.diag(np.diag(A)), J.T @ r[0]); 
        for _ in range(6):
            r2 = res((p + dp)[None])[0]
            if r2 @ r2 <= q: break
            dp /= 4
        else: break
        p = p + dp; lam /= 10
        if q - r2 @ r2 < 1e-3: break
    C = np.linalg.inv(A); r = res(p[None])[0]; X, V = g.state(p[None]); return dict(p=p, C=C, chi=float(r @ r), res=(r[:2 * len(obs)].reshape(-1, 2) * sg[:, None] * 206264.806), el={a: float(v[0]) for a, v in orbit.elements(X, V).items()}, g=g, fr=fr)
def draws(f, n=300, seed=1):
    p = np.random.default_rng(seed).multivariate_normal(f['p'], f['C'], n); X, V = f['g'].state(p); p = p[(V * V).sum(1) < 2 * l.GM / np.linalg.norm(X, axis=1)]; return np.r_[f['p'][None], p]
def where(f, mjds, n=300, site=None):
    S = orbit.pack(f['fr'], draws(f, n), np.zeros(1)); return c.places(S, [tdb(m) for m in mjds], site or l.site), S
if __name__ == '__main__':
    k, obs = sys.argv[1], json.load(open(sys.argv[2])); f = nfit(k, obs, 'notess' not in sys.argv); X = orbit.elements(*f['g'].state(draws(f))); print('chi2 %.2f, ground numbers %d' % (f['chi'], 2 * len(obs))); [print('  %-5s %.4f  (16 to 84%%: %.4f to %.4f)' % (a, v, *np.percentile(X[a], [16, 84]))) for a, v in f['el'].items()]; [print('  ', o[4], r.round(3).tolist()) for o, r in zip(obs, f['res'])]
    for m in map(float, [a for a in sys.argv[3:] if a != 'notess']):
        (ra, de), = where(f, [m])[0]; print('  MJD %.4f RA %.5f Dec %.5f err %.2f %.2f' % (m, ra[0], de[0], ra.std() * np.cos(np.radians(de[0])) * 3600, de.std() * 3600))
