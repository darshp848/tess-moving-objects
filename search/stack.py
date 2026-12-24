"""Blind shift-and-stack of one cleaned cube, forward and reversed.

python -m search.stack DIR MODE [tile ...]   writes DIR/peaks_MODE_{fwd,rev}.json, one tile at a time, resumable.
"""
import json, sys, time, numpy as np
from pathlib import Path
from scipy.ndimage import maximum_filter
from . import geom, clean
from .clib import L, ptr, direct
from .load import get_wcs
SIDE = 256
NG = 8     # segments reported per candidate


class Field:
    def __init__(self, d, mode, tag=''):
        self.d = Path(d); self.mode = mode; self.meta = json.load(open(self.d / 'meta.json')); self.cfg = geom.RANGES[mode]
        self.t = np.array(json.load(open(self.d / f't_{mode}.json'))); self.w = get_wcs(self.meta)
        self.N = np.load(self.d / f'N_{mode}{tag}.npy', mmap_mode='r'); self.D = np.load(self.d / f'D_{mode}{tag}.npy', mmap_mode='r')
        self.obs = geom.observer(np.array([b['btjd'] for b in self.meta['bins']])); self.tref = float((self.t[0] + self.t[-1]) / 2)
        T = len(self.t); self.eg = np.linspace(self.t[0], self.t[-1] + 1e-6, NG + 1); self.g = np.clip(np.searchsorted(self.eg, self.t, 'right') - 1, 0, NG - 1)
        n = self.cfg['nseg']; e = np.linspace(self.t[0], self.t[-1] + 1e-6, n + 1); tb = np.searchsorted(self.t, e); tb[0] = 0; tb[-1] = T
        self.tb = np.unique(tb).astype('i4')      # empty segments vanish

    def tile(self, x0, y0): return geom.Tile(self.w, x0 + SIDE / 2, y0 + SIDE / 2, self.t, self.obs, self.tref)


def plan(F, tile, par, sign):
    """Integer shifts: track j = segment velocity cell + offset at the segment centre."""
    t, tb, cfg = F.t, F.tb, F.cfg; S = len(tb) - 1; nt = len(par)
    tm = np.array([(t[a] + t[b - 1]) / 2 for a, b in zip(tb[:-1], tb[1:])]); R = F.obs(tm)
    hd = .3; off = np.empty((nt, S, 2)); vel = np.empty((nt, S, 2))
    for d in np.unique(par[:, 0]):
        k = np.where(par[:, 0] == d)[0]
        p0 = tile.path(d, par[k, 1], par[k, 2], tm, R=R); off[k] = p0
        p1 = tile.path(d, par[k, 1], par[k, 2], tm - hd, R=F.obs(tm - hd)); p2 = tile.path(d, par[k, 1], par[k, 2], tm + hd, R=F.obs(tm + hd))
        vel[k] = (p2 - p1) / (2 * hd)
    off *= sign; vel *= sign
    ex = np.rint(off).astype('i2'); q = cfg['seg_dv']; iv = np.rint(vel / q).astype(int)
    l1seg, ds, dsoff = [], [], []; e2 = np.empty((nt, S), 'i4'); n = 0; pos = 0
    rx, ry, rw, rh = [np.empty(S, 'i4') for _ in range(4)]
    for s in range(S):
        u, inv = np.unique(iv[:, s] @ np.array([10000, 1]), return_inverse=True); first = np.zeros(len(u), int); first[inv] = np.arange(nt)
        e2[:, s] = inv + n; dt = t[tb[s]:tb[s + 1]] - tm[s]
        for f in first:
            l1seg.append(s); dsoff.append(pos); ds.append(np.rint(dt[:, None] * iv[f, s] * q)); pos += len(dt); n += 1
        rx[s], ry[s] = ex[:, s].min(0); rw[s], rh[s] = ex[:, s].max(0) - ex[:, s].min(0) + SIDE
    return dict(l1seg=np.array(l1seg, 'i4'), ds=np.concatenate(ds).astype('i2'), dsoff=np.array(dsoff, 'i8'), e2=e2, ex=ex,
                rx=rx, ry=ry, rw=(rw + 31) // 32 * 32, rh=rh)


def stack(F, x0, y0, par, tile, sign, dmin):
    p = plan(F, tile, par, sign); best = np.zeros((SIDE, SIDE), 'f4'); idx = np.full((SIDE, SIDE), -1, 'i4'); bd = np.zeros((SIDE, SIDE), 'f4')
    r = L.search(ptr(F.N), ptr(F.D), F.N.shape[1], len(F.tb) - 1, ptr(F.tb), len(p['l1seg']), *[ptr(p[k]) for k in ('l1seg', 'ds', 'dsoff', 'rx', 'ry', 'rw', 'rh')],
                 x0, y0, SIDE, len(par), ptr(p['e2']), ptr(p['ex']), clean.UN, clean.UD, dmin, ptr(best), ptr(idx), ptr(bd))
    assert r == 0
    return best, idx, bd


def score(F, px, py, nan=False):
    a, b = direct(F.N, F.D, px, py, F.g, NG, clean.UN, clean.UD)
    return a, b, a.sum(1) / np.sqrt(np.maximum(b.sum(1), 1e-3))


def noise(F, tile, par, sign, x0, y0, dmin, n=6000, seed=1):
    """Spread of random track sums: the empirical S/N unit of the tile."""
    r = np.random.default_rng(seed); j = r.integers(len(par), size=n); D = np.empty((n, len(F.t), 2))
    for d in np.unique(par[j, 0]):
        k = np.where(par[j, 0] == d)[0]; D[k] = tile.path(d, par[j[k], 1], par[j[k], 2])
    P = sign * D + np.c_[r.uniform(x0, x0 + SIDE, n), r.uniform(y0, y0 + SIDE, n)][:, None]
    a, b, z = score(F, P[:, :, 0], P[:, :, 1]); z = z[b.sum(1) > dmin]; m = np.median(z)
    return float(m), float(1.4826 * np.median(abs(z - m))), len(z), b


def refine(F, tile, p, sign, xy, dv):
    """Pattern search on (x, y, va, vb, delta) with interpolated sums."""
    pxrad = np.linalg.norm(tile.co[1:3], axis=1).mean() * 100
    cur = np.array([xy[0], xy[1], p[1] / p[0] * pxrad, p[2] / p[0] * pxrad, np.log(p[0])]); step = np.array([.5, .5, dv * .5, dv * .5, .06]); best = -9
    def ev(C):
        Q = np.stack([sign * tile.path(np.exp(c[4]), c[2] * np.exp(c[4]) / pxrad, c[3] * np.exp(c[4]) / pxrad) + c[:2] for c in C])
        return score(F, Q[:, :, 0], Q[:, :, 1])
    a, b, z = ev(cur[None]); best = z[0]; seg = (a[0], b[0])
    for it in range(14):
        C = [cur + s * step * np.eye(5)[i] for i in range(5) for s in (-1, 1)]
        # position/velocity are free, so distance steps keep the mean pixel velocity by refitting next round
        a, b, z = ev(np.array(C)); k = z.argmax()
        if z[k] > best + 1e-4: cur, best, seg = C[k], z[k], (a[k], b[k])
        else: step = step / 2
        if step[0] < .06: break
    return cur, float(best), seg


def one_tile(F, x0, y0, sign, par, T, ng, top):
    _, _, _, b = noise(F, T, par, sign, x0, y0, 0., 1500, 5); dmin = float(.25 * np.percentile(b.sum(1), 90))
    m, sd, n, _ = noise(F, T, par, sign, x0, y0, dmin)
    z, idx, bd = stack(F, x0, y0, par, T, sign, dmin); Z = (z - m) / sd
    pk = (Z == maximum_filter(Z, 9)) & (idx >= 0); yy, xx = np.where(pk); o = np.argsort(-Z[yy, xx])[:top]; pxr = np.linalg.norm(T.co[1:3], axis=1).mean() * 100
    hits = []
    for k in o:
        p = par[idx[yy[k], xx[k]]]; c, s, (a, b) = refine(F, T, p, sign, (x0 + xx[k], y0 + yy[k]), F.cfg['dv'])
        dl = float(np.exp(c[4])); va, vb = c[2] * dl / pxr, c[3] * dl / pxr; q = sign * T.path(dl, va, vb) + c[:2]; v = geom.linear(F.t, q, F.tref)
        hits.append(dict(rank=len(hits), x=float(c[0]), y=float(c[1]), vx=float(v[0]), vy=float(v[1]), delta=dl, va=float(va), vb=float(vb),
                         z0=float(Z[yy[k], xx[k]]), z=(s - m) / sd, d=float(b.sum()), seg=[round(float(u / np.sqrt(max(w, 1e-3)) / sd), 2) for u, w in zip(a, b)],
                         segd=[round(float(w), 1) for w in b], ends=q[[0, -1]].round(1).tolist()))
    hits.sort(key=lambda h: -h['z'])
    return dict(mean=m, sd=sd, ntrack=len(par), nshape=ng, dmin=dmin, hits=hits)


W = {}


def init(d, mode, tag):
    L.omp_set_num_threads(1); W['F'] = Field(d, mode, tag)


def job(a):
    x0, y0, signs, top = a; F = W['F']; T = F.tile(x0, y0); par, ng = geom.tracks(T, F.cfg)
    return f'{x0}_{y0}', {s: one_tile(F, x0, y0, s, par, T, ng, top) for s in signs}


def run(d, mode='fast', signs=(1, -1), only=None, tag='', top=100, out=None, procs=4):
    """Resumable: finished tiles are kept in the peaks files."""
    from multiprocessing import get_context
    from concurrent.futures import ProcessPoolExecutor, as_completed
    out = Path(out or d); t0 = time.time(); grid = only or [(x, y) for y in range(0, 2048, SIDE) for x in range(0, 2048, SIDE)]
    Field(d, mode, tag)          # makes the observer cache once
    fs = {s: out / f'peaks_{mode}{tag}_{"fwd" if s > 0 else "rev"}.json' for s in signs}; done = {s: json.load(open(f)) if f.exists() else {} for s, f in fs.items()}
    todo = [(x, y, signs, top) for x, y in grid if any(f'{x}_{y}' not in done[s] for s in signs)]
    with ProcessPoolExecutor(procs, mp_context=get_context('spawn'), initializer=init, initargs=(d, mode, tag)) as p:
        for i, f in enumerate(as_completed([p.submit(job, a) for a in todo])):
            key, r = f.result()
            for s in signs: done[s][key] = r[s]
            if i % 4 == 3 or i == len(todo) - 1:
                for s in signs:
                    q = Path(str(fs[s]) + '.tmp'); json.dump(done[s], open(q, 'w')); q.rename(fs[s])
                print(f'{time.time()-t0:.0f}s search {mode}{tag} tiles {i+1}/{len(todo)} top', {s: round(max((h["z"] for h in r[s]["hits"]), default=0), 1) for s in signs}, flush=True)
    return done


if __name__ == '__main__': run(sys.argv[1], sys.argv[2])
