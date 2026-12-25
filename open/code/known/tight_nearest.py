"""Nearest tracklets of the whole file to C17 and C76, any motion, and the two 2022 tracklets that were open for C17. Test: the real Subaru link S010, orbit from two of its tracklets' nights, third must lie on it. tight_nearest.py KNOWNDIR TRACKS.json WORKDIR"""
import sys; from tight import *
Q = np.load(D / 'itf_all.npz'); qk, qt = Q['key'], Q['t']; qu = A.uv(Q['ra'], Q['dec']); EN = A.earth(DAYS)
def near(o, n=4, only=None):
    c, u = where(o, DAYS, EN); j = np.clip((qt - DAYS[0]).astype(int), 0, len(DAYS) - 2); f = (qt - DAYS[j])[:, None]; s = np.linalg.norm(qu - c[j] * (1 - f) - c[j + 1] * f, axis=1) * AS; k = np.argsort(s)[:n] if only is None else np.flatnonzero([str(x)[:7] in only for x in qk]); O_ = np.array([A.site(qt[z:z + 1], str(qk[z])[7:10])[0] for z in k]); c, u = where(o, qt[k], O_); x, dw = off(c, u, qu[k]); m, sg = mahal(x, dw, 1.); c2, _ = where(o, qt[k] + 1, O_ + A.earth(qt[k] + 1) - A.earth(qt[k])); v = unit2(c[:, None], c2[:, None])[:, 0]
    return [(str(qk[z]), 'mag %.1f' % Q['mag'][z], 'off %.0f %.0f arcsec' % tuple(dw[i]), 'our error %.1f' % sg[i], 'motion %.0f %.0f expected %.0f %.0f' % (Q['vx'][z], Q['vy'][z], *v[i])) for i, z in enumerate(k)]
for no, nm in (('C17', 'A33'), ('C76', 'A35')):
    o = orbit_of(no, nm); print(no); [print('  ', x) for x in near(o)]
    if no == 'C17': [print('   open before:', x) for x in near(o, only=('C7EJKV2', 'P21sbYD'))]
# test
w = [i for i, k in enumerate(qk) if str(k)[:7] in ('H442549', 'H259564')]; X = []
for i in w:
    for f in (0, 1): r, d = Q['ra'][i] + f * Q['dt'][i] * Q['vx'][i] / 3600 / np.cos(np.radians(Q['dec'][i])), Q['dec'][i] + f * Q['dt'][i] * Q['vy'][i] / 3600; t = qt[i] + f * Q['dt'][i]; X.append([t, *A.uv(r, d), *A.site(np.array([t]), 'T09')[0]])
X = np.array(sorted(X)); el = lambda M: elements_to_state(59.371 * (1 - .3738), .3738, *np.radians([18.465, 134.332, 248.14]), M / (np.sqrt(K2) / 59.371**1.5))[0]; M = min(np.linspace(-np.pi, np.pi, 20001), key=lambda M: np.linalg.norm((lambda v: v / np.linalg.norm(v))(el(M)[:3] - X[0, 4:7]) - X[0, 1:4])); y0 = el(M); sc = np.r_[np.full(3, .01), np.full(3, 1e-6)]
E, N = basis(X[:, 1:4]); f = lambda z: np.r_[(lambda d: np.r_[(d * E).sum(1), (d * N).sum(1)] * AS / .15)(model(y0 + z * sc, X[0, 0], X[:, 0], X[:, 4:7], T, gm, G0, 4.) - X[:, 1:4]), z * .3]; r = least_squares(f, np.zeros(6), x_scale='jac'); cv = np.linalg.inv(r.jac.T @ r.jac); L = np.linalg.cholesky(cv); y = y0 + r.x * sc; dr = y + (np.random.default_rng(1).normal(size=(60, 6)) @ L.T) * sc
print('test S010'); [print('  ', x) for x in near(dict(tab=tables(np.r_[y[None], dr], X[0, 0])))]
