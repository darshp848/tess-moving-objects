"""The test in the other direction: all orbits that fit a one-sector track, carried to the dates at which short-arc and published objects were observed.
  1. cloud: distance and radial speed on a grid, place and motion fitted to five TESS places; kept if chi2 < best + 16 and bound to the Sun
  2. each member runs on a two-body orbit to the dates of every object of work/pool.npz (tools: desk/pub.py); an object stays if one member passes within
     0.4 deg plus the local spacing of the cloud at its first, middle and last date
  3. one n-body orbit through the TESS places (10 arcsec) and the object's three places (0.7 arcsec). chi2 has 10 degrees of freedom."""
import numpy as np, core
from kernels import _drift_all
from scipy.interpolate import CubicSpline
NODE = np.arange(2452000.5, 2461600, 25.); SUN = None; POOL = None
def pool():
    global POOL, SUN
    if POOL is None:
        POOL = dict(np.load(core.DL / 'work/pool.npz')); SUN = core.P[(NODE - core.TG).astype(int), 0]
        t = np.clip(POOL['t'], NODE[0], NODE[-1] - 1e-6); POOL['k'] = ((t - NODE[0]) // 25).astype(int); POOL['f'] = (t - NODE[0]) / 25 - POOL['k']; POOL['use'] = POOL['t'].min(1) > NODE[0]
    return POOL
def places(t_btjd, u, sig=10.):
    t = np.asarray(t_btjd) + 2457000.; return core.Set(t, core.tess(t), u, np.full(len(t), sig))
def cloud(S, d0, near_au=None):
    fr = core.Frame(S); out = []; M = np.stack([np.ones(len(S.t)), S.t - fr.t0], 1); D = d0 * np.geomspace(.55, 1.8, 81); VR = np.linspace(-1, 1, 21)
    G = np.full((len(D), len(VR), 6), np.nan); C = np.full(G.shape[:2], np.inf)
    for a, d in enumerate(D):
        vmax = np.sqrt(2 * core.GM / max(d - .5, 2.))
        for b, f in enumerate(VR):
            p = np.array([0, 0, 0, 0, 1 / d, f * vmax / d])
            for _ in range(3): k = np.linalg.lstsq(M, -core.off(p, S, fr) / core.AS, rcond=None)[0]; p[:2] += k[0]; p[2:4] += k[1]
            c = float(((core.off(p, S, fr) / S.sig[:, None])**2).sum()); X = core.tostate(p, fr.F, fr.o0); k0 = int(round(fr.t0 - core.TG)); x = X[:3] - core.P[k0, 0]; v = X[3:] - (core.P[k0 + 1, 0] - core.P[k0 - 1, 0]) / 2
            if v @ v < 2 * core.GM / np.linalg.norm(x): G[a, b] = np.r_[x, v]; C[a, b] = c
    ok = C < C.min() + 16; return fr, G, C, ok
def test(S, d0, Vp, nmax=150):
    """S: TESS places (core.Set). Returns the best objects with chi2 of the joint fit and the largest TESS offset."""
    P = pool(); fr, G, C, ok = cloud(S, d0)
    if not ok.any(): return dict(members=0, screened=0, best=[])
    m = np.argwhere(ok); Y0 = G[ok]; n = len(m); nn = len(NODE); Y = np.repeat(Y0, nn, 0); _drift_all(Y, np.tile(NODE - fr.t0, n)); H = (Y[:, :3].reshape(n, nn, 3) + SUN).astype(np.float32); W = (Y[:, 3:].reshape(n, nn, 3) + 0).astype(np.float32)
    f = P['f'][..., None].astype(np.float32); k = P['k']; lut = {tuple(x): i for i, x in enumerate(m)}
    nb = np.array([[lut.get((a + 1, b), lut.get((a - 1, b), i)), lut.get((a, b + 1), lut.get((a, b - 1), i))] for i, (a, b) in enumerate(m)])
    U = np.empty((n, len(k), 3, 3), np.float32) if n * len(k) < 3e7 else None; best = np.full(len(k), 1e9); who = np.zeros(len(k), int); T_ = P['u'].astype(np.float32); Q = []
    for i in range(n):
        x = (1 + 2 * f) * (1 - f)**2 * H[i][k] + f * (1 - f)**2 * 25 * W[i][k] + f * f * (3 - 2 * f) * H[i][np.minimum(k + 1, nn - 1)] + f * f * (f - 1) * 25 * W[i][np.minimum(k + 1, nn - 1)]
        d = x - P['obs'].astype(np.float32); d /= np.linalg.norm(d, axis=-1, keepdims=True); s = np.degrees(np.linalg.norm(d - T_, axis=-1)).max(1); b = s < best; best[b] = s[b]; who[b] = i; Q.append(d[:, 1].astype(np.float16) if n > 150 else d[:, 1])
    Q = np.array(Q); j = np.arange(len(k)); gap = np.max([np.degrees(np.linalg.norm((Q[who, j] - Q[nb[who, a], j]).astype(np.float32), axis=-1)) for a in (0, 1)], 0)
    keep = np.flatnonzero((best < .4 + 1. * gap) & P['use'] & ~(P['V'] > Vp + 3)); keep = keep[np.argsort((best / (.4 + gap))[keep])]; res = []
    for q in keep[:nmax]:
        g = P['arc'][q] > 0; T = core.Set(P['t'][q], P['obs'][q], P['u'][q], np.full(3, .7)); A = S + T; y = Y0[who[q]]; k0 = int(round(fr.t0 - core.TG)); X = np.r_[y[:3] + core.P[k0, 0], y[3:] + (core.P[k0 + 1, 0] - core.P[k0 - 1, 0]) / 2]
        r = core.fit(A, [fr.par(X, fr.t0)], fr, 5)                            # quick look; only fits on their way down go on
        if r is None or not r[1] < 3000: continue
        r = core.fit(A, [r[0]], fr, 20)
        o = core.off(r[0], S, fr); el = core.elements(core.tostate(r[0], fr.F, fr.o0), fr.t0); res.append(dict(name=str(P['name'][q]), chi2=round(float(r[1]), 1), tess_max=round(float(np.hypot(*o.T).max()), 1), arc_days=round(float(P['arc'][q]), 1), a=round(float(el['a']), 1), e=round(float(el['e']), 2), i=round(float(el['i']), 1), r=round(float(el['r']), 1), V=None if not np.isfinite(P['V'][q]) else round(float(P['V'][q]), 1), dates=[round(float(x), 1) for x in P['t'][q][[0, 2]]]))
    return dict(members=n, screened=len(keep), fitted=min(len(keep), nmax), best=sorted(res, key=lambda r: r['chi2'])[:4])
