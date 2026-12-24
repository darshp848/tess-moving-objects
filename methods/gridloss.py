"""Share of the ideal S/N kept by the best grid track, from the real shift tables, without noise.

For random orbits: S/N of a grid track = mean over bins of A(position error), A = normalised autocorrelation of the PRF
(after matched filtering and bilinear phase average), weights equal. Schemes differ in how positions are rounded.
python -m methods.gridloss DIR
"""
import search, json, sys, numpy as np
from pathlib import Path
from scipy.ndimage import map_coordinates
from search import geom, prf, stack, clean


def auto(meta):
    """Matched-filter response to a unit source at offset (dx, dy) from the filter centre, normalised to its phase mean at 0."""
    A = prf.model(meta['sector'], meta['cam'], meta['ccd'], 1024, 1024); K = prf.kernel(A, 3); g = np.arange(-3, 3.01, .1); X, Y = [a.ravel() for a in np.meshgrid(g, g)]
    S = prf.stamp(A, X, Y, 3); R = (S * K).sum((1, 2)).reshape(len(g), len(g)); return R / R[30, 30], g


def resp(R, D):
    return map_coordinates(R, [np.clip(D[..., 1] * 10 + 30, 0, 60), np.clip(D[..., 0] * 10 + 30, 0, 60)], order=1)


def positions(F, tile, par, scheme, seg_dv, half=1):
    """Offsets actually summed, (track, T, 2). scheme: double (as in stack.plan), sub (level-1 tables at 1/half pixel phase), single."""
    t, tb = F.t, F.tb; P = np.empty((len(par), len(t), 2))
    for d in np.unique(par[:, 0]): k = par[:, 0] == d; P[k] = tile.path(d, par[k, 1], par[k, 2])
    if scheme == 'exact': return P
    if scheme == 'single': return np.rint(P)
    O = np.empty_like(P); hd = .3
    for a, b in zip(tb[:-1], tb[1:]):
        tm = (t[a] + t[b - 1]) / 2; q = [np.empty((len(par), 2)) for _ in range(3)]
        for d in np.unique(par[:, 0]):
            k = par[:, 0] == d
            for i, s in enumerate((0, -hd, hd)): q[i][k] = tile.path(d, par[k, 1], par[k, 2], np.array([tm + s]), R=F.obs(np.array([tm + s])))[:, 0]
        v = np.rint((q[2] - q[1]) / (2 * hd) / seg_dv) * seg_dv; o = np.rint(q[0] * half) / half; e = np.floor(o + 1e-9); fr = o - e
        O[:, a:b] = e[:, None] + np.rint((t[a:b] - tm)[None, :, None] * v[:, None] + fr[:, None])
    return O


def go(d, schemes, n=60, seed=5):
    F = stack.Field(d, 'fast', '_m'); R, _ = auto(F.meta); r = np.random.default_rng(seed); cfg = dict(F.cfg); out = {s[0]: [] for s in schemes}; size = {}
    tiles = [(768, 768), (1536, 256), (256, 1536)]; g = np.arange(-2, 3); G = np.array([(x, y) for x in g for y in g])
    for x0, y0 in tiles:
        T = F.tile(x0, y0); inj = []
        while len(inj) < n:
            dl = np.exp(r.uniform(*np.log(cfg['delta']))); rh = np.linalg.norm(T.R0 + dl * T.n); vm = np.sqrt(1.6 * geom.GM / rh); s = vm * np.sqrt(r.uniform()); a = r.uniform(0, 2 * np.pi)
            va, vb = s * np.cos(a), s * np.sin(a)
            if (va * T.e + vb * T.q) @ T.east <= 0: continue
            q = T.path(dl, va, vb, vr=r.normal(0, .25 * vm)); v = geom.linear(F.t, q, F.tref)
            if 6 <= np.hypot(*v) <= 18: inj.append((q + r.uniform(-.5, .5, 2), v))
        for name, sch, over, half in schemes:
            c = {**cfg, **over}; par, ng = geom.tracks(T, c); size.setdefault(name, []).append(len(par)); F.cfg = c
            if 'nseg' in over:
                e = np.linspace(F.t[0], F.t[-1] + 1e-6, c['nseg'] + 1); tb = np.searchsorted(F.t, e); tb[0] = 0; tb[-1] = len(F.t); keep = F.tb; F.tb = np.unique(tb).astype('i4')
            for q, v in inj:
                k = np.where(np.hypot(*(par[:, 3:5] - v).T) < 3.5 * c['dv'])[0]; P = positions(F, T, par[k], sch, c['seg_dv'], half)
                best = max(resp(R, q[None] - P - u).mean(1).max() for u in G); out[name].append((best, np.hypot(*v)))
            if 'nseg' in over: F.tb = keep
        print('tile', x0, y0, flush=True)
    for name in out:
        a = np.array(out[name]); lo, mi, hi = [a[(a[:, 1] >= p) & (a[:, 1] < q), 0].mean() for p, q in ((6, 10), (10, 14), (14, 18.1))]
        print(f'{name:34s} tracks {np.mean(size[name]):7.0f}  mean {a[:,0].mean():.3f}  10% {np.percentile(a[:,0],10):.3f}  worst {a[:,0].min():.3f}   6-10 {lo:.3f} 10-14 {mi:.3f} 14-18 {hi:.3f}', flush=True)
    return out


if __name__ == '__main__':
    go(sys.argv[1], [('present', 'double', {}, 1), ('half-pixel level 1', 'double', {}, 2), ('third-pixel level 1', 'double', {}, 3), ('half-pixel, seg_dv .5', 'double', dict(seg_dv=.5), 2),
                     ('single rounding', 'single', {}, 1), ('no rounding', 'exact', {}, 1), ('dv .11', 'double', dict(dv=.11), 1), ('dv .11 half-pixel', 'double', dict(dv=.11), 2), ('dv .18 half-pixel', 'double', dict(dv=.18), 2), ('dv .11 no rounding', 'exact', dict(dv=.11), 1), ('tol .5 half-pixel', 'double', dict(tol=.5), 2)])
