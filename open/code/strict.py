"""Moved regions, counted by the written rule: a chain must hold a source in every one of the NEED exposures (indices), all on one member of the bundle.
strict.py NO OBS.json FIELD.json NEED(0,1,2) [N]"""
import sys, json, itertools, numpy as np, cloud, orbfit
no, of, ff, need = sys.argv[1:5]; need = [int(v) for v in need.split(',')]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 1000; obs = [tuple(o) for o in json.load(open(of))]; D = json.load(open(ff)); C = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C, obs); W = orbfit.where(f, [D['mids'][k] for k in need], ['decam'] * len(need), n=3000); X = []
for k, p in zip(need, W):
    F = np.array(D['field'][k]).reshape(-1, 4); c = np.cos(np.radians(p[1])); X.append((np.c_[((p[4] - p[0] + 180) % 360 - 180) * c, p[5] - p[1]] * 3600, np.c_[((F[:, 0] - p[0] + 180) % 360 - 180) * c, F[:, 1] - p[1]] * 3600))
A = np.hstack([x[0] for x in X]); m = A.mean(0); V = np.linalg.inv(np.cov(A.T) + np.eye(A.shape[1]) * .15); lim = {4: 13.3, 6: 16.8, 8: 20.1}[A.shape[1]]           # 1% of a true chain is lost
found = []
def count(s):
    L = [(x[1] if not found else np.delete(x[1], [t[i] for t in found], 0)) - s for i, x in enumerate(X)]; n = 0; S = [q[np.einsum('ni,ij,nj->n', q - m[2*i:2*i+2], np.linalg.inv(np.cov(A[:, 2*i:2*i+2].T) + np.eye(2) * .15), q - m[2*i:2*i+2]) < 16] for i, q in enumerate(L)]
    if any(len(q) == 0 for q in S) or np.prod([len(q) for q in S]) > 2e6: return n
    for t in itertools.product(*S):
        d = np.hstack(t) - m
        if d @ V @ d < lim:
            n += 1
            if not s.any(): real.append([int(np.argmin(np.hypot(*(x[1] - u).T))) for x, u in zip(X, t)])
    return n
real = []; print('at the true place:', count(np.zeros(2)), real); found = real                 # the chain itself is taken out: the region is long and a small shift would find it again
rng = np.random.default_rng(2); c = [count(r * np.array([np.cos(a), np.sin(a)])) for r, a in zip(rng.uniform(30, 420, N), rng.uniform(0, 6.283, N))]; print('moved regions with such a chain:', sum(v > 0 for v in c), 'of', N)
