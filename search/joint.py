"""One orbit against two or more cleaned cubes.

    S = joint.posterior([F1, F2], [hit1, hit2], S1)     # S1 = orbit.posterior(F1, hit1); returns the same kind of dict

log L = sum of z^2 / 2 over the sectors (each with its own flux). The first sector uses the two-body path of orbit.Model;
the others use the numerical orbit (Sun, 8 planets) carried from the first. Prior as in orbit.posterior.
"""
import time
import numpy as np
from scipy.interpolate import CubicSpline
from . import known, orbit
C = known.CLIGHT


class Far:
    """Pixel paths in another sector, for parameters of the first sector's Model."""

    def __init__(self, F, hit, fr, n=9, h=8., register=True):
        self.F = F; self.fr = fr; self.h = h; self.w = F.w; O = known.tess(F.meta['sector']); ra, de = np.deg2rad(F.w.all_pix2world([[hit['x'], hit['y']]], 0)[0]); u = np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
        self.tn = np.linspace(F.t[0], F.t[-1], n); self.ts = self.tn - O(self.tn) @ u / C; self.ob = O(self.ts); self.drift = np.zeros((len(F.t), 2)); self.norm = orbit.tile_norm(F, hit)
        if register: d = orbit.drift(F.meta, hit['x'], hit['y']); self.drift = np.c_[[np.polyval(np.polyfit(d[:, 0] - F.tref, d[:, i], 3), F.t - F.tref) for i in (1, 2)]].T

    def nodes(self, q):
        jd = self.ts + 2457000; O = orbit.Orbits(q['bary'], q['jd'], min(jd[0], q['jd'].min()) - 4 * self.h, max(jd[-1], q['jd'].max()) + 2 * self.h, h=self.h)
        return np.stack([np.stack(known.sky2pix(self.w, *known.unit2sky(O.seen(t, o)[0])), 1) for t, o in zip(jd, self.ob)], 1)      # n, nodes, 2

    def path(self, p, nodes=False):
        X = self.nodes(orbit.pack(self.fr, p, np.zeros(len(p)))); ok = np.isfinite(X).all((1, 2)); Q = np.full((len(p), len(self.F.t), 2), -99.)
        if ok.any(): Q[ok] = CubicSpline(self.tn, X[ok], axis=1)(self.F.t) + self.drift
        return (Q, X) if nodes else Q


def posterior(Fs, hits, S1, n=1000, walkers=64, steps=1500, seed=0, log=print):
    rng = np.random.default_rng(seed); M = orbit.Model(Fs[0], hits[0]['x'], hits[0]['y']); n1 = orbit.tile_norm(Fs[0], hits[0]); far = [Far(F, h, S1['frame']) for F, h in zip(Fs[1:], hits[1:])]; t0 = time.time()

    def lp(p):
        d = np.exp(p[:, 4]); X, V = M.state(p); r = np.linalg.norm(X, axis=1); ve = np.sqrt(2 * orbit.GM / r); ok = (d > orbit.DMIN) & (d < orbit.DMAX) & ((V * V).sum(1) < ve**2) & (np.abs(p[:, :2]).max(1) < .003); z = np.zeros((len(p), 1 + len(far))); out = np.full(len(p), -np.inf)
        if ok.any():
            z[ok, 0] = orbit.zscore(Fs[0], M.path(p[ok]), n1)
            for j, f in enumerate(far):
                Q, X = f.path(p[ok], True); g = np.hypot(*(X[:, len(f.tn) // 2] - [hits[j + 1]['x'], hits[j + 1]['y']]).T) < 5; z[ok, j + 1] = np.where(g, orbit.zscore(f.F, Q, f.norm), -99.)       # stay on the given peak
            out[ok] = (np.maximum(z[ok], 0)**2 / 2).sum(1) + 3 * np.log(d[ok] / ve[ok]); out[(z < -50).any(1)] = -np.inf
        return out, z
    # starts: orbits of the first posterior that pass near the other peaks
    ch = S1['chain']; pick = []
    for a in range(0, len(ch), 40000):
        q = ch[a:a + 40000]; D = 0
        for f, h in zip(far, hits[1:]): X = f.nodes(orbit.pack(S1['frame'], q, np.zeros(len(q)))); D = np.maximum(D, np.hypot(*(X[:, len(f.tn) // 2] - [h['x'], h['y']]).T))
        k = np.where(D < 4)[0]; pick.append(q[k])
    p = np.concatenate(pick); log(f'  {len(p)} of {len(ch)} single-sector orbits pass within 4 px of the other peaks, {time.time()-t0:.0f} s', flush=True)
    l, z = lp(p[:3000]); k = np.argsort(-l)[:walkers]; P, l, z = p[k].copy(), l[k], z[k]; near = len(p)
    if len(P) < walkers: raise ValueError('too few starting orbits')
    c = np.empty((steps, walkers, 6)); zz = np.empty((steps, walkers, z.shape[1])); half = walkers // 2; acc = 0
    for s in range(steps):
        for a, b in ((slice(0, half), slice(half, None)), (slice(half, None), slice(0, half))):
            A, B = P[a], P[b]; m = len(A)
            if s % 3 == 2: j = np.argsort(rng.random((m, len(B))), 1)[:, :2]; N = A + rng.choice([1., .7, .35], (m, 1)) * (B[j[:, 0]] - B[j[:, 1]]); lq = 0.
            else: g = (rng.random(m) + 1)**2 / 2; o = B[rng.integers(len(B), size=m)]; N = o + g[:, None] * (A - o); lq = 5 * np.log(g)
            nl, nz = lp(N); y = np.log(rng.random(m)) < nl + lq - l[a]; P[a] = np.where(y[:, None], N, A); l[a] = np.where(y, nl, l[a]); z[a] = np.where(y[:, None], nz, z[a]); acc += y.mean() / 2
        c[s], zz[s] = P, z
        if s % 100 == 99: log(f'  step {s+1} acceptance {acc/(s+1):.2f} median z {np.median(z, 0).round(2)} {time.time()-t0:.0f} s', flush=True)
    b = steps // 3; f = c[b:].reshape(-1, 6); fz = zz[b:].reshape(-1, z.shape[1]); k = rng.choice(len(f), n, replace=False); fr = S1['frame']; tot = np.sqrt((np.maximum(fz, 0)**2).sum(1)); i = tot.argmax(); S = orbit.pack(fr, f[k], tot[k]); el = S['el']; pc = lambda v: [round(float(x), 4) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]
    S.update(frame=fr, chain=f, chain_z=tot, sector_z=fz, best=orbit.pack(fr, f[i][None], tot[i:i + 1]), t0=S1['t0'], Rsun=S1['Rsun'], V=S1.get('V'))
    S['summary'] = dict({q: pc(el[q]) for q in el}, delta=pc(S['delta']), retrograde=float((el['i'] > 90).mean()), z_best=fz[i].round(2).tolist(), z_median=np.median(fz, 0).round(2).tolist(), autocorr=[round(float(orbit.autocorr(c[b:, :, j]))) for j in range(6)], acceptance=round(acc / steps, 2), start_orbits=near); return S
