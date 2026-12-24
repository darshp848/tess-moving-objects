"""Orbit cloud of ONE of the two TESS tracks (0: S28, 1: S68): distance log-uniform 12 to 80 au, radial speed within the escape speed, bound orbits (energy ratio < 1), TESS errors 5" and 0.5"/day."""
import sys, json, numpy as np
k = int(sys.argv[1]); jds = [float(v) for v in sys.argv[2:]]; sys.argv = ['x']; sys.path[:0] = ['/home/user/pairE_data/linker/tools/c', '/home/user/pairE_data/code']
import link, orb
J = json.load(open('/home/user/pairE_data/tracks.json')); L = dict(J['tracks'][k]['line'], sigma_pos=5., sigma_rate=.5); D = link.Data([dict(line=L, id='0')]); rng = np.random.default_rng(5 + k); A = np.stack([np.ones(len(D.t)), D.t - D.t0], 1); Ps = []
nf = json.load(open('/home/user/pairE_data/tracks.json'))['tracks'][k]
while len(Ps) < 3000:
    g = 1 / np.exp(rng.uniform(np.log(12), np.log(80))); p = np.array([0, 0, 0, 0, g, rng.uniform(-1, 1) * np.sqrt(2 * link.GM * g) * g])
    y = D.Y + (rng.normal(size=2) * 5 + np.outer(D.t - D.t.mean(), rng.normal(size=2) * .5)) / link.AS
    for _ in range(3): q = np.linalg.lstsq(A, y - D.pred(p), rcond=None)[0]; p[:2] += q[0]; p[2:4] += q[1]
    u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X = D.o0 + u / p[4]; V = (p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / p[4]
    r = D.res(p)[:-2]
    x = X - link.PP[int(round(D.t0 - link.PT[0])), 0]; kk = int(round(D.t0 - link.PT[0])); v = V - (link.PP[kk + 1, 0] - link.PP[kk - 1, 0]) / 2
    if (v @ v) * np.linalg.norm(x) / 2 / link.GM < 1 and np.linalg.norm(x) > 8: Ps.append(np.r_[X, V, np.linalg.norm(x), (v @ v) * np.linalg.norm(x) / 2 / link.GM, D.t0])
Ps = np.array(Ps); t0 = Ps[0, -1]; orb.T0 = t0; X, V = Ps[:, :3], Ps[:, 3:6]; el = orb.elements(X, V); print('t0', t0, {a: np.round(np.percentile(b, [2.5, 50, 97.5]), 2).tolist() for a, b in el.items()}); np.savez(f'/home/user/pairE_data/single{k}.npz', X=X, V=V, t0=t0)
if jds:
    tt, O = orb.ctio(np.array(jds)); r, d, _ = orb.seen(X, V, tt, O)
    for j, jd in enumerate(jds):
        a, b, e, c = orb.ell(r[:, j], d[:, j]); w, U = np.linalg.eigh(c); pr = (e - np.median(e, 0)) @ U; print('JD %.3f RA %.4f Dec %.4f' % (jd, a, b), 'E pct 2.5 16 50 84 97.5', np.percentile(e[:, 0], [2.5, 16, 50, 84, 97.5]).round(0), 'N', np.percentile(e[:, 1], [2.5, 16, 50, 84, 97.5]).round(0), 'across', np.percentile(pr[:, 0], [2.5, 97.5]).round(0), 'along', np.percentile(pr[:, 1], [2.5, 97.5]).round(0)); i = el['i'] < 90; print('   i<90 share', i.mean().round(2), 'their E', np.percentile(e[i, 0], [2.5, 50, 97.5]).round(0), 'N', np.percentile(e[i, 1], [2.5, 50, 97.5]).round(0))
