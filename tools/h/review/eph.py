import sys, numpy as np, pickle
sys.path.insert(0, sys.argv[2]); import myfit as M, ephem
class Q: pass
def grid(idx, t, ns=60):
    tr = [M.Tr(M.T[i]) for i in idx]; b, t0 = M.fit(tr); q = Q(); q.t = t; q.obs = ephem.earth(t)
    def radec(s): u = M.dirs(s, t0, [q])[0]; return np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2]))
    ra, de = radec(b.x); cov = np.linalg.pinv(b.jac.T @ b.jac); R = []
    for z in np.random.default_rng(3).multivariate_normal(np.zeros(6), cov, ns):
        if M.elems(b.x + z)['a'] < 0: continue
        r2, d2 = radec(b.x + z); R.append(np.hypot((r2 - ra) * np.cos(np.radians(de)), d2 - de) * 3600)
    return ra, de, np.percentile(np.array(R), 95, axis=0), len(R)
t = np.arange(2458261.5, 2461400.5, 1.0); out = {'t': t}
for lab, idx in (('p2', [0, 1, 2]), ('p1', [3, 4])):
    ra, de, s, n = grid(idx, t); out[lab] = (ra, de, s); print(lab, n, 'samples')
    for jd in (2458300.5, 2458849.5, 2459580.5, 2460310.5, 2461125.5, 2461385.5): k = np.argmin(abs(t - jd)); print(f'  JD {t[k]} RA {ra[k]:.3f} Dec {de[k]:.3f}  95% radius {s[k]:.0f} arcsec')
pickle.dump(out, open(sys.argv[3], 'wb'))
