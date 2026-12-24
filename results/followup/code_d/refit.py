"""Orbit from the TESS cloud and ground positions. The cube is gone, so the TESS part is a smooth model of the chain: position and
angular speed (4 numbers) as a quadratic function of ln(distance) and radial speed, with the scatter left over."""
import sys, pickle, json
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_d')
import numpy as np
from zs import D0, f, known, orbit
f.SITE['bok'] = (-111.6004, 31.9629, 2071)


def model(S):
    ch = S['chain']; l0, g0 = ch[:, 4].mean(), ch[:, 5].mean(); sl, sg = ch[:, 4].std(), ch[:, 5].std(); B = lambda p: np.c_[np.ones(len(p)), (u := (p[:, 4] - l0) / sl), (v := (p[:, 5] - g0) / sg), u * u, u * v, v * v, u**3, u * u * v, u * v * v, v**3]; K = np.linalg.lstsq(B(ch), ch[:, :4], rcond=None)[0]; r = ch[:, :4] - B(ch) @ K; iC = np.linalg.inv(np.cov(r.T)); return lambda p: ((q := p[:, :4] - B(p) @ K) @ iC * q).sum(1)


def fit(S, obs, steps=3000, nw=64, seed=1, log=print, ztf=None, start=None):
    """obs: list of (mjd, site, ra, dec, error in arcsec)."""
    M = orbit.Model.__new__(orbit.Model); M.__dict__.update(S['frame']); chi = model(S); rng = np.random.default_rng(seed); lo, hi = min(o[0] for o in obs), max(o[0] for o in obs)
    def c2(p):
        q = orbit.pack(S['frame'], p, np.zeros(len(p))); T0 = 2457000 + S['t0']; C = f.Cloud.__new__(f.Cloud); C.T0 = T0; C.O = orbit.Orbits(q['bary'], q['jd'], min(lo + 2400000.5, T0) - 3 - (hi - lo > 200) * 20, max(hi + 2400000.5, T0) + 3 + (hi - lo > 200) * 20, h=8. if hi - lo > 200 else 2.); r = [f.offsets(C.at(o[0], o[1]), o[2], o[3]) for o in obs]; return np.array([(a / o[4], b / o[4]) for (a, b), o in zip(r, obs)]).reshape(-1, len(p))
    def lp(p):
        X, V = M.state(p); r = np.linalg.norm(X, axis=1); ve = np.sqrt(2 * orbit.GM / r); ok = ((V * V).sum(1) < ve**2) & (p[:, 4] > 0) & (p[:, 4] < 5.7); out = np.full(len(p), -np.inf)
        if ok.any(): out[ok] = -.5 * chi(p[ok]) - .5 * (c2(p[ok])**2).sum(0) + 3 * (p[ok, 4] - np.log(ve[ok]))
        if ztf is not None and ok.any(): out[ok] += np.maximum(ztf(p[ok]), 0)**2 / 2
        return out
    ch = S['chain'][rng.choice(len(S['chain']), 20000, replace=False)]; d = (c2(ch)**2).sum(0); P = ch[np.argsort(d)[:nw]]
    from scipy.optimize import least_squares        # move starts onto the ground positions by linear steps in position and speed
    for _ in range(4):
        R = c2(P); J = np.empty((len(R), 4, len(P)))
        for k, h in enumerate((1e-6, 1e-6, 1e-7, 1e-7)): Q = P.copy(); Q[:, k] += h; J[:, k] = (c2(Q) - R) / h
        for i in range(len(P)): P[i, :4] -= np.linalg.lstsq(J[:, :, i], R[:, i], rcond=1e-9)[0]
    if start is not None: P = start
    l = lp(P); g = np.isfinite(l); P = P[g][rng.integers(g.sum(), size=nw)] * (1 + 1e-9 * rng.normal(size=(nw, 6))); l = lp(P); out = []; ol = []
    for s in range(steps):
        for a, b in ((slice(0, nw // 2), slice(nw // 2, None)), (slice(nw // 2, None), slice(0, nw // 2))):
            A, B = P[a], P[b]; m = len(A)
            if s % 2: j = np.argsort(rng.random((m, len(B))), 1)[:, :2]; Y = A + rng.choice([1., .6, .3], (m, 1)) * (B[j[:, 0]] - B[j[:, 1]]); lq = 0.
            else: z = (rng.random(m) + 1)**2 / 2; o = B[rng.integers(len(B), size=m)]; Y = o + z[:, None] * (A - o); lq = 5 * np.log(z)
            nl = lp(Y); y = np.log(rng.random(m)) < nl + lq - l[a]; P[a] = np.where(y[:, None], Y, A); l[a] = np.where(y, nl, l[a])
        if s >= steps // 3: out.append(P.copy()); ol.append(l.copy())
    c = np.concatenate(out); print('acceptance: distinct states', len(np.unique(c[:, 4])), 'of', len(c)) ; ol = np.concatenate(ol); best = c[ol.argmax()][None]; q = orbit.pack(S['frame'], c[rng.choice(len(c), 4000)], np.zeros(4000)); pc = lambda v: [round(float(x), 3) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]
    info = dict(elements={k: pc(v) for k, v in q['el'].items()}, delta=pc(q['delta']), tess_chi2_best=round(float(chi(best)[0]), 2), ground_residuals_best=(c2(best)[:, 0] * np.repeat([o[4] for o in obs], 2)).round(3).tolist(), epoch_jd_tdb=float(orbit.pack(S['frame'], best, np.zeros(1))['jd'][0]), best_barycentric_icrf=orbit.pack(S['frame'], best, np.zeros(1))['bary'][0].tolist(), rhat=[round(float(np.sqrt(1 + np.var([w.mean(0)[k] for w in np.array(out).transpose(1, 0, 2)]) / np.mean([w.var(0)[k] for w in np.array(out).transpose(1, 0, 2)]))), 2) for k in range(6)]); log(json.dumps(info), flush=True)
    return dict(S, chain=c, chain_z=np.zeros(len(c)), el=q['el'], delta=q['delta'], helio=q['helio'], bary=q['bary'], jd=q['jd'], best=best, info=info)


if __name__ == '__main__':
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); obs = json.load(open(D0 / 'ground.json')); S2 = fit(S, obs); pickle.dump((h, S2), open(D0 / 'orbit2.pkl', 'wb')); C = f.Cloud(S2, 1500, -420, 420); m = C.T0 - 2400000.5
    for d in (-400, -200, -100, -45, -30, 0, 15.5, 30, 45, 100, 200, 400): print(d, [round(v, 5) for v in C.middle(m + d, 'ztf')], flush=True)
