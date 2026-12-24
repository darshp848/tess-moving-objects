"""One orbit for the TESS sectors (Gaussian form of worker D's joint chain, errors widened 1.5 times), ZTF images and single positions.
fit.py OUT.pkl [--ztf NAME d0 d1]... [--pos positions.json]     positions: [[mjd, site, ra, dec, error arcsec], ...]"""
import sys; args = sys.argv[1:]; sys.argv = ['fit', 'run']
from zt import *
def load_set(name, d0, d1, S):
    """Images as in the test: those that hold the target place."""
    rows = [r for r in json.load(open(D0 / f'rows_{name}.json')) if d0 <= r['day'] <= d1]; c = S['chain'][::max(1, len(S['chain']) // 300)]; E, N = tracks(S, c, rows); psi, phi, ok, _ = images(rows); g = [r for i, r in enumerate(ok) if phi[i, HALF + int(round(np.median(N[r]))) - 10:HALF + int(round(np.median(N[r]))) + 11, HALF + int(round(np.median(E[r]))) - 10:HALF + int(round(np.median(E[r]))) + 11].mean() / np.median(phi[i][phi[i] > 0]) > .3]; rows = [rows[r] for r in g]; psi, phi, ok, _ = images(rows); return [rows[i] for i in ok], psi, phi
def snr(sets, S, p):
    out = np.zeros(len(p)); T = []
    for rows, psi, phi in sets:
        E, N = tracks(S, p, rows); H = HALF; x, y = np.clip(E + H, 0, 2 * H - 1.01), np.clip(N + H, 0, 2 * H - 1.01); a, b = x.astype(int), y.astype(int); g, h = x - a, y - b; i = np.arange(len(rows))[:, None]; u_, v_ = [((1 - h) * ((1 - g) * M[i, b, a] + g * M[i, b, a + 1]) + h * ((1 - g) * M[i, b + 1, a] + g * M[i, b + 1, a + 1])).sum(0) for M in (psi, phi)]; s = u_ / np.sqrt(np.maximum(v_, 1e-9)); T.append((s, 25 - 2.5 * np.log10(np.maximum(u_ / v_, 1e-6)))); out += np.maximum(s, 0)**2 / 2
    return out, T
def fit(S, sets, pos, steps=500, nw=96, seed=1, wide=1.5):
    ch = np.unique(S['chain'], axis=0); mu = np.median(ch, 0); L = np.linalg.cholesky(np.cov(ch.T)); rng = np.random.default_rng(seed)
    def lp(X):
        p = mu + X @ L.T; q = orbit.pack(S['frame'], p, np.zeros(len(p))); l = -.5 * (X**2).sum(1) / wide**2
        if sets: l = l + snr(sets, S, p)[0]
        if pos:
            C = f.Cloud.__new__(f.Cloud); C.T0 = 2457000 + S['t0']; m = [o[0] for o in pos]; C.O = orbit.Orbits(q['bary'], q['jd'], min(min(m) + 2400000.5, C.T0) - 20, max(max(m) + 2400000.5, C.T0) + 20, h=6.)
            for o in pos: e, n = f.offsets(C.at(o[0], o[1]), o[2], o[3]); l = l - .5 * (e**2 + n**2) / o[4]**2
        return l
    X = rng.normal(size=(9000, 6)) * 1.3; l = np.concatenate([lp(X[k:k + 1500]) for k in range(0, 9000, 1500)]); k = np.argsort(-l)[:nw]; X, l = X[k], l[k]; keep = []
    for s in range(steps):
        for a, b in ((slice(0, nw // 2), slice(nw // 2, None)), (slice(nw // 2, None), slice(0, nw // 2))):
            A, B = X[a], X[b]; m = len(A)
            if s % 2: j = np.argsort(rng.random((m, len(B))), 1)[:, :2]; Y = A + rng.choice([1., .6, .3], (m, 1)) * (B[j[:, 0]] - B[j[:, 1]]); lq = 0.
            else: z = (rng.random(m) + 1)**2 / 2; o = B[rng.integers(len(B), size=m)]; Y = o + z[:, None] * (A - o); lq = 5 * np.log(z)
            nl = lp(Y); y = np.log(rng.random(m)) < nl + lq - l[a]; X[a] = np.where(y[:, None], Y, A); l[a] = np.where(y, nl, l[a])
        if s >= steps // 2: keep.append((X.copy(), l.copy()))
    c = np.concatenate([k[0] for k in keep]); ol = np.concatenate([k[1] for k in keep]); b = c[ol.argmax()]; p = mu + c @ L.T; return p, mu + (L @ b)[None], b
def summary(S, p, best, bx, sets, pos):
    q = orbit.pack(S['frame'], p[::7], np.zeros(len(p[::7]))); print('elements', {k: np.percentile(v, [2.5, 50, 97.5]).round(3).tolist() for k, v in q['el'].items()}); print('distance of the best orbit from the TESS orbit, sigma', round(float(np.sqrt((bx**2).sum())), 2)); 
    if sets: print('S/N, r of each ZTF set on the best orbit', [(round(float(a[0]), 2), round(float(b[0]), 2)) for a, b in snr(sets, S, best)[1]])
    C = f.Cloud(dict(S, chain=best, chain_z=np.zeros(1)), 1, -900, 60, h=6.)
    for o in pos: e, n = f.offsets(C.at(o[0], o[1]), o[2], o[3]); print('  position', round(o[0], 3), 'measured minus orbit "', round(-float(e[0]), 2), round(-float(n[0]), 2))
if __name__ == '__main__':
    h, S = pickle.load(open(D0 / 'orbitJ.pkl', 'rb')); sets = []; pos = json.load(open(D0 / args[args.index('--pos') + 1])) if '--pos' in args else []
    for i, a in enumerate(args):
        if a == '--ztf': sets.append(load_set(args[i + 1], float(args[i + 2]), float(args[i + 3]), S))
    T0 = time.time(); p, best, bx = fit(S, sets, pos); summary(S, p, best, bx, sets, pos); q = orbit.pack(S['frame'], p[::3], np.zeros(len(p[::3]))); b = orbit.pack(S['frame'], best, np.zeros(1)); R = dict(S, chain=p, chain_z=np.zeros(len(p)), el=q['el'], bary=q['bary'], jd=q['jd'], helio=q['helio'], delta=q['delta'], best=best, best_bary=b['bary'][0].tolist(), best_jd=float(b['jd'][0])); pickle.dump((h, R), open(D0 / args[0], 'wb')); print(round(time.time() - T0), 's')
