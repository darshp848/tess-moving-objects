"""Orbit cloud of pair E from the four TESS tracks: Metropolis chains; no wall at e = 1, energy ratio v^2 r / 2GM up to 1.10; TESS errors set to 5 arcsec and 0.5 arcsec/day."""
import sys, json, numpy as np
sys.argv = ['x']; sys.path[:0] = ['/home/user/pairE_data/linker/tools/c', '/home/user/pairE_data/code']
import link, orb
J = json.load(open('/home/user/pairE_data/tracks4.json')); SP, SR = float(np.hypot(5., 13.)), .5
T = [dict(line=dict(t['line'], sigma_pos=SP, sigma_rate=SR), id=str(i)) for i, t in enumerate(J['tracks'])]
D = link.Data(T); print('t0', D.t0); p0 = np.array(J['fit']['par'])
def state(P):
    u = P[:, :1] * D.F[0] + P[:, 1:2] * D.F[1] + D.F[2]; X = D.o0 + u / P[:, 4:5]; V = (P[:, 2:3] * D.F[0] + P[:, 3:4] * D.F[1] + P[:, 5:6] * u) / P[:, 4:5]; return X, V
def lp(p):
    if not 1 / 60 < p[4] < 1 / 8: return -np.inf
    r = D.res(p); r = r[:-2]                      # without the two priors of link.py
    X, V = state(p[None]); q = orb.elements(X, V)['ratio'][0]
    return -np.inf if q > 1.10 else -.5 * r @ r
_, c, cov = link.lm(D, p0); s = np.sqrt(np.diag(cov)); print('formal sigma of distance', s[4] / p0[4]**2, 'chi2 with these errors', c, flush=True)
rng = np.random.default_rng(3); L = np.linalg.cholesky(cov / np.outer(s, s) + 1e-12 * np.eye(6)) * s[:, None]; out = []
for ch in range(4):
    p, l = p0.copy(), lp(p0); acc = 0; Ch = []; A = L * .9
    for k in range(9000):
        z = p + A @ rng.normal(size=6) * (1 if k % 5 else .2); m = lp(z)
        if np.log(rng.random()) < m - l: p, l = z, m; acc += 1
        Ch.append(np.r_[p, l])
        if k in (1000, 2500): q = np.array(Ch[k // 3:])[:, :6]; sd = q.std(0) + 1e-14; A = np.linalg.cholesky(np.cov((q / sd).T) + 1e-9 * np.eye(6)) * sd[:, None]
    out.append(np.array(Ch[3000:])); X, V = state(out[-1][:, :6]); el = orb.elements(X, V); print('chain', ch, 'accept %.2f' % (acc / 9000), 'chi2 min %.2f' % (-2 * out[-1][:, 6].max()), {k: np.round(np.percentile(v, [2.5, 50, 97.5]), 4).tolist() for k, v in el.items()}, flush=True)
A = np.vstack(out)[::12]; X, V = state(A[:, :6]); np.savez('/home/user/pairE_data/cloud4_13.npz', X=X, V=V, chi2=-2 * A[:, 6], par=A[:, :6]); print(len(A), 'orbits kept, unbound share %.2f' % (orb.elements(X, V)['ratio'] > 1).mean())
