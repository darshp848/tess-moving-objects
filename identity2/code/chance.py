"""How often would a link with a wrong place match some published object? The TESS places of every two-sector group are moved by 1 to 4 deg along the sky (12 copies), and go through the same screen and the same fit. chance.py OUT"""
import sys, json, pickle, numpy as np, core, joint, screen
from concurrent.futures import ProcessPoolExecutor
G = [k for k in joint.C if not k.endswith('_t0') and (k[0] == 'L' or k in ('A2', 'A3', 'A5', 'A6', 'A7', 'A9', 'A13'))]
def rot(ax, a): c, s = np.cos(a), np.sin(a); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) * c + s * K + (1 - c) * np.outer(ax, ax)
def run(a):
    g, k = a; r = np.random.default_rng(1000 * k + sum(map(ord, g))); T = joint.tess(g); X = joint.C[g][:900]; t0 = float(joint.C[g + '_t0']); ob = core.earth(np.array([t0]))[0]
    pole = np.array([0, -np.sin(np.radians(23.4393)), np.cos(np.radians(23.4393))]); R = rot(pole, np.radians(r.choice([-1, 1]) * r.uniform(1, 4)))      # turn the whole orbit about the ecliptic pole: same plane tilt, motion and distance, another longitude
    Q = np.array([screen.places(np.r_[R @ x[:3], R @ x[3:]], t0) for x in X]).astype(np.float32); s = np.array([screen.deg(np.einsum('nk,k->n', Q[:, j], screen.U.reshape(-1, 3)[j])).min() for j in range(len(screen.t))]).reshape(-1, 3); keep = [screen.nm[j] for j in np.where((s <= .25).all(1))[0]]; ob = 0
    # places the turned orbit would have shown to TESS: best orbit turned, plus the real residuals of the lines
    x0 = X[0]; D0 = core.look(x0, t0, T.t, T.obs, core.P, core.MASS); D1 = core.look(np.r_[R @ x0[:3], R @ x0[3:]], t0, T.t, T.obs, core.P, core.MASS); n = lambda v: v / np.linalg.norm(v, axis=1)[:, None]; D0, D1 = n(D0), n(D1); e = np.stack([((T.u - D0) * T.E).sum(1), ((T.u - D0) * T.N).sum(1)], 1); S1 = core.Set(T.t, T.obs, D1, T.sig); T2 = core.Set(T.t, T.obs, n(D1 + e[:, :1] * S1.E + e[:, 1:] * S1.N), T.sig); out = []
    for nm in keep:
        try:
            d, _ = (joint.PUB[nm], 0) if nm[0] != 'M' else joint.mpcobs(nm[2:]); m = len(d['t'])
            if m < 3: continue
            Gs = core.Set(d['t'], d['obs'], core.unit(d['ra'], d['dec']), np.full(m, .5)); fr = core.Frame(Gs); st = core.ranging(Gs, fr); st += [fr.par(joint.MP[nm][9], joint.MP[nm][10])] if nm in joint.MP else []; al = core.fit(Gs, st, fr, 80); jt = core.fit(Gs + T2, [al[0]] + [fr.par(np.r_[R @ x[:3], R @ x[3:]], t0) for x in X[:3]], fr, 100); z = core.off(jt[0], Gs + T2, fr); out.append((nm, m, float(np.hypot(*z[m:].T).max()), joint.rms(z[:m]) - joint.rms(core.off(al[0], Gs, fr))))
        except Exception as ex: out.append((nm, 0, 1e9, 1e9))
    return g, k, len(keep), out
if __name__ == '__main__':
    n = c = 0; L = []
    with ProcessPoolExecutor(4) as ex:
        for g, k, kept, o in ex.map(run, [(g, k) for k in range(int(sys.argv[2])) for g in G]): n += 1; c += kept; L += [(g, k, *x) for x in o if x[2] < 21 and x[3] < .15]
    print(len(G), 'groups', n, 'turned copies; pairs kept', c, '; passing (1) and (2):', len(L), L); json.dump(dict(groups=len(G), copies=n, kept=c, passing=L), open(sys.argv[1], 'w'))
