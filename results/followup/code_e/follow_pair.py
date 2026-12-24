"""follow_pair.py PEAK N : take the N-th best pair, refine, and predict every listed exposure; look up NSC objects there."""
import sys, pickle, numpy as np, link_ground as l, cloud as c
from search import known, orbit
def fitset(k, obs, starts, sg=.2):
    """obs: list of (mjd, ra, dec). Returns best p, chi2, elements, model, 6x6 covariance."""
    n, x, s = l.ALL[k]; t, h = c.track(n, x); g = l.G(s, t).ground([o[0] + 2400000.5 + 69.184 / 86400 for o in obs]); Y = g.pl(np.array([known.sky2unit(o[1], o[2]) for o in obs])); p, ch, el = g.fit(starts, np.broadcast_to(Y, (len(starts),) + Y.shape), sg); b = ch.argmin(); p0 = p[b]
    st = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-4, 1e-7]); w = np.r_[np.full(9, c.SIG), np.full(len(obs), sg)] / 206264.806; f = lambda p: (g.pl(g.sky(p[None]))[0] / w[:, None]).ravel(); J = np.stack([(f(p0 + st[i] * np.eye(6)[i]) - f(p0 - st[i] * np.eye(6)[i])) / 2 / st[i] for i in range(6)], 1)
    X, V = g.state(p0[None]); d = np.exp(p0[4]); vs = np.sqrt(2 * l.GM / np.linalg.norm(X)) / d; A = J.T @ J; A[5, 5] += 4 / vs**2; C = np.linalg.inv(A); r = (g.pl(g.sky(p0[None]))[0] - np.r_[g.Y, Y])[9:] * 206264.806
    return p0, float(ch[b]), {a: float(v[b]) for a, v in el.items()}, g, C, r
def places(k, g, p0, C, mjds, n=400, seed=0):
    p = np.random.default_rng(seed).multivariate_normal(p0, C, n); X, V = g.state(p); p = p[(V * V).sum(1) < 2 * l.GM / np.linalg.norm(X, axis=1)]; p = np.r_[p0[None], p]
    S = orbit.pack({a: getattr(g, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}, p, np.zeros(len(p))); return c.places(S, [m + 2400000.5 + 69.184 / 86400 for m in mjds], l.site), S
if __name__ == '__main__':
    k, j = sys.argv[1], int(sys.argv[2]); N, o = l.run(k, log=False); o = sorted(o, key=lambda o: o['chi'])[j]; obs = [(N[o['im'][0]]['mjd'], *o['a'][:2]), (N[o['im'][1]]['mjd'], *o['q'][:2])]
    p0, ch, el, g, C, r = fitset(k, obs, np.array([o['p']])); print(o['im'], 'chi2 %.2f' % ch, {a: round(v, 2) for a, v in el.items()})
    S, im = pickle.load(open(l.D + k + '.pkl', 'rb')); P, _ = places(k, g, p0, C, [i[1] for i in im])
    for i, (ra, de) in zip(im, P):
        cd = np.cos(np.radians(de[0])); print('  ', i[0], i[2], 'RA %.5f Dec %.5f sd %.1f %.1f' % (ra[0], de[0], ra.std() * cd * 3600, de.std() * 3600)); m = l.singles(k, i[0], i[2])
        if m is None: continue
        for x in m:
            d = np.array([(float(x['ra']) - ra[0]) * cd, float(x['dec']) - de[0]]) * 3600
            if np.hypot(*d) < 4: print('       NSC %.1f %.1f' % tuple(d), {a: x[a] for a in ('ndet', 'ndetg', 'ndetr', 'ndeti', 'gmag', 'gerr', 'rmag', 'imag', 'mjd', 'deltamjd', 'fwhm', 'class_star')})
