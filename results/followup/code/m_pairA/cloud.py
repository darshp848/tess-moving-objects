"""Orbit cloud of pair A from its three TESS tracks: Metropolis chains; TESS errors 4 arcsec and 0.5 arcsec/day, widened by 1.5 (6 arcsec, 0.75 arcsec/day)."""
import sys, json, numpy as np
sys.argv = ['x']; sys.path[:0] = ['/home/user/pairA_data/linker/tools/c', '/home/user/pairA_data/code']
import link, orb
J = json.load(open('/home/user/pairA_data/tracks.json')); SP, SR = 6., .75
T = [dict(line=dict(t['line'], sigma_pos=SP, sigma_rate=SR), id=str(i)) for i, t in enumerate(J['tracks'])]
D = link.Data(T); print('t0', D.t0); assert D.t0 == orb.T0; p0 = np.array(J['fit']['par'])
def state(P):
    u = P[:, :1] * D.F[0] + P[:, 1:2] * D.F[1] + D.F[2]; X = D.o0 + u / P[:, 4:5]; V = (P[:, 2:3] * D.F[0] + P[:, 3:4] * D.F[1] + P[:, 5:6] * u) / P[:, 4:5]; return X, V
def lp(p):
    r = D.res(p); return -.5 * r[:-2] @ r[:-2]
_, c, cov = link.lm(D, p0); s = np.sqrt(np.diag(cov)); print('formal sigma of distance', s[4] / p0[4]**2, 'chi2 with these errors', c, flush=True)
rng = np.random.default_rng(3); L = np.linalg.cholesky(cov / np.outer(s, s) + 1e-12 * np.eye(6)) * s[:, None]; out = []
for ch in range(4):
    p, l = p0.copy(), lp(p0); acc = 0; Ch = []; A = L * .9
    for k in range(6000):
        z = p + A @ rng.normal(size=6) * (1 if k % 5 else .2); m = lp(z)
        if np.log(rng.random()) < m - l: p, l = z, m; acc += 1
        Ch.append(np.r_[p, l])
    out.append(np.array(Ch[500:])); X, V = state(out[-1][:, :6]); el = orb.elements(X, V); print('chain', ch, 'accept %.2f' % (acc / 6000), 'chi2 min %.2f' % (-2 * out[-1][:, 6].max()), {k: np.round(np.percentile(v, [2.5, 50, 97.5]), 4).tolist() for k, v in el.items()}, flush=True)
A = np.vstack(out)[::11]; X, V = state(A[:, :6]); np.savez('/home/user/pairA_data/cloud.npz', X=X, V=V, chi2=-2 * A[:, 6], par=A[:, :6]); print(len(A), 'orbits kept')
