"""Steps 1 and 2 of the rule on NSC DR2 single detections: sources on two or more nights that fit one bound orbit with the TESS track."""
import sys, pickle, json, glob, itertools, numpy as np, cloud as c
from explist_ctl import CTL
from predict_images import site
from search import known, orbit
from scipy.stats import chi2
D = '/root/work/fu13/'; ALL = {**c.PEAKS, **CTL}; GM, C = orbit.GM, orbit.C; B = {'g': 'g', 'r': 'r', 'i': 'i', 'z': 'z'}
FW = json.load(open(D + 'fwhm.json')) if glob.glob(D + 'fwhm.json') else {}


class G(c.M):
    """TESS points plus ground points (jd TDB, RA, Dec)."""
    def ground(self, jds):
        s = lambda t: known.sun_state(np.atleast_1d(t))[0]
        self.dt = np.r_[self.dt[:9], np.array(jds) - 2457000 - self.t0]; self.R = np.r_[self.R[:9], np.array([site(j) - s(j)[0] for j in jds])]; return self

    def fit(self, p, Y, sg=.2, wall=True):
        """Gauss-Newton for many source sets at once. Y (n, m, 2) tangent-plane ground positions."""
        n = len(p); m = Y.shape[1]; s = np.r_[np.full(9, c.SIG), np.full(m, sg)] / 206264.806; T = np.broadcast_to(self.Y[:9], (n, 9, 2)); Z = np.concatenate([T, Y], 1); st = np.array([1e-6, 1e-6, 1e-8, 1e-8, 1e-4, 1e-7])
        def res(p):
            r = ((self.pl(self.sky(p)) - Z) / s[:, None]).reshape(n, -1); X, V = self.state(p); u = (V * V).sum(1) * np.linalg.norm(X, axis=1) / (2 * GM); vs = np.sqrt(2 * GM / np.linalg.norm(X, axis=1)) / np.exp(p[:, 4]); return np.c_[r, 30 * np.maximum(u - .97, 0), .5 * p[:, 5] / vs]
        lam = np.full(n, 1e-3); r = res(p); q = (r * r).sum(1)
        for _ in range(14):
            J = np.stack([(res(p + st[k] * np.eye(6)[k]) - r) / st[k] for k in range(6)], -1); A = np.einsum('nki,nkj->nij', J, J); g = np.einsum('nki,nk->ni', J, r); dg = np.einsum('nii->ni', A)
            dp = -np.linalg.solve(A + (lam[:, None] * dg)[:, None] * np.eye(6) + 1e-30 * np.eye(6), g[..., None])[..., 0]; dp[:, 4] = np.clip(dp[:, 4], -.3, .3); r2 = res(p + dp); q2 = (r2 * r2).sum(1); ok = np.isfinite(q2) & (q2 < q); p = np.where(ok[:, None], p + dp, p); r = np.where(ok[:, None], r2, r); q = np.where(ok, q2, q); lam = np.where(ok, lam / 5, lam * 5).clip(1e-9, 1e6)
        X, V = self.state(p); return p, q, orbit.elements(X, V)


def singles(k, im, band):
    f = [x for x in glob.glob(D + f'obj_{k}_{im[:12]}*.pkl')]
    if not f: return None
    return pickle.load(open(f[0], 'rb'))


def sources(k, im, mjd, band, snmin=5.):
    m = singles(k, im, band)
    if m is None: return None
    b = band; fw = FW.get(im); o = []
    a = [x for x in m if int(x['ndet']) == 1 and abs(float(x['mjd']) - mjd) < .0012]
    # a pair of exposures some minutes apart gives ndet 2 for a slow mover
    a += [x for x in m if int(x['ndet']) == 2 and abs(float(x['mjd']) - mjd) < .02 and float(x['deltamjd'] or 0) < .03]
    for x in a:
        try: e = float(x[b + 'err']); g = float(x[b + 'mag'])
        except ValueError: continue
        if g > 90 or e > 1.0857 / snmin: continue
        w = float(x['fwhm']) if x['fwhm'] else np.nan; o.append((float(x['ra']), float(x['dec']), g, 1.0857 / e, w, float(x['class_star'] or 0), x['id']))
    return o


def run(k, shift=(0, 0), log=True, star=True):
    n, x, s = ALL[k]; S, im = pickle.load(open(D + k + '.pkl', 'rb')); t, h = c.track(n, x); N = {}
    for i, mj, b, (ra, de) in im:
        if b not in B: continue
        o = sources(k, i, mj, b)
        if o is None or not o: 
            if log: print('   ', i, b, 'no NSC data')
            continue
        fw = np.array([q[4] for q in o]); st = [q[4] for q in o if q[5] > .8]; w0 = FW.get(i) or (np.median(st) if st else np.median(fw))
        a0, d0 = np.median(ra), np.median(de); cd = np.cos(np.radians(d0)); X = np.array([(ra - a0) * cd, de - d0]) * 3600; iv = np.linalg.inv(np.cov(X) + 4 * np.eye(2)); L = []
        for q in o:
            v = np.array([(q[0] - a0) * cd, q[1] - d0]) * 3600 - shift; q2 = v @ iv @ v
            if q2 < 5.99 and (not star or .7 < q[4] / w0 < 1.3): L.append((*q, q2, *v))
        N[i] = dict(mjd=mj, band=b, L=L, X=X, a0=a0, d0=d0, cd=cd)
        if log: print('   ', i, b, 'fwhm %.2f' % w0, 'S/N>=5 singles in 0.14 deg:', len(o), 'in ellipse, star-like:', len(L))
    E = sorted(N); P = []
    for u, v in itertools.combinations(E, 2):
        A, Q = N[u], N[v]
        if abs(A['mjd'] - Q['mjd']) < .5 or not A['L'] or not Q['L']: continue
        Z = np.r_[A['X'], Q['X']]; iv = np.linalg.inv(np.cov(Z) + np.diag([4] * 4))
        for a in A['L']:
            for q in Q['L']:
                w = np.r_[a[-2:], q[-2:]]
                if w @ iv @ w < 20: P.append((u, v, a, q, w))
    # every pair: fit
    out = []
    for u, v, a, q, w in P:
        Z = np.r_[N[u]['X'], N[v]['X']]; j = ((Z.T - w)**2).sum(1).argsort()[:6]; g = G(s, t).ground([N[e]['mjd'] + 2400000.5 + 69.184 / 86400 for e in (u, v)]); sh = lambda e, z: (z[0] - shift[0] / 3600 / N[e]['cd'], z[1] - shift[1] / 3600)
        U = np.array([known.sky2unit(*sh(u, a)), known.sky2unit(*sh(v, q))]); Y = g.pl(U); p0 = S['p'][j]; p, ch, el = g.fit(p0, np.broadcast_to(Y, (len(j), 2, 2))); b = ch.argmin()
        if ch[b] < chi2.isf(.01, 4): out.append(dict(im=(u, v), a=a, q=q, chi=float(ch[b]), r=float(el['r'][b]), a_=float(el['a'][b]), e=float(el['e'][b]), i=float(el['i'][b]), p=p[b]))
    if log:
        for o in sorted(out, key=lambda o: o['chi']): print('      pair', o['im'], 'mags %.2f %.2f S/N %.0f %.0f fwhm %.2f %.2f' % (o['a'][2], o['q'][2], o['a'][3], o['q'][3], o['a'][4], o['q'][4]), 'chi2 %.1f r %.1f a %.1f e %.2f i %.1f' % (o['chi'], o['r'], o['a_'], o['e'], o['i']), 'RA %.5f %.5f / %.5f %.5f' % (*o['a'][:2], *o['q'][:2]))
    return N, out


if __name__ == '__main__':
    rng = np.random.default_rng(1)
    for k in sys.argv[1:]:
        print(k, ALL[k]); N, o = run(k); c0 = []
        for _ in range(40):
            r, a = rng.uniform(80, 250), rng.uniform(0, 2 * np.pi); c0.append(len(run(k, (r * np.cos(a), r * np.sin(a)), False)[1]))
        print('   pairs that fit one orbit:', len(o), '; in 40 shifted places: mean %.2f, share with any %.2f' % (np.mean(c0), np.mean(np.array(c0) > 0)), c0, flush=True)
