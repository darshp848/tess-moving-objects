"""Plant tracks that cross the gap, into the binned images of both chips BEFORE star subtraction.
Random orbits off the grid, sub-pixel places, PRF at the local pixel phase, motion inside a bin integrated (as search/inject.py).
"Crossing": middle of the track inside the searched strip (250 px on either side of the gap, or in the gap), and at least
10% of the bins on EACH chip. V uniform in 19.5 to 22.5."""
import json, shutil, numpy as np
from pathlib import Path
from search import geom, prf
from search.load import get_wcs
from search.inject import VT, ZP
from . import mosaic as M


def run(sec, cam, a, b, n=200, seed=1, mags=(19.5, 22.5), share=.10, dst='cube_inj.npy', write=True):
    o, da, db, ka, kb = M.setup(sec, cam, a, b); meta = json.load(open(o / 'meta.json')); mb = json.load(open(db / 'meta.json')); w = get_wcs(meta); f = M.v2b(meta, mb); cfg = geom.RANGES['fast']; r = np.random.default_rng(1000 * sec + seed)
    t = np.array([q['btjd'] for q in meta['bins']]); tref = (t[0] + t[-1]) / 2; obs = geom.observer(t); sub = (np.arange(3) - 1) / 3 / 24; ts = (t[:, None] + sub).ravel(); Rs = obs(ts); out = []; add = [{}, {}]; tried = 0; same = 0
    while len(out) < n:
        x, y = r.uniform(M.EDGE - 250, 886 + 250), r.uniform(5, 2042); T = geom.Tile(w, x, y, t, obs, tref); dl = np.exp(r.uniform(*np.log(cfg['delta']))); rh = np.linalg.norm(T.R0 + dl * T.n)
        vm = np.sqrt(1.6 * geom.GM / rh); s = vm * np.sqrt(r.uniform()); an = r.uniform(0, 2 * np.pi); va, vb = s * np.cos(an), s * np.sin(an)
        if (va * T.e + vb * T.q) @ T.east <= 0: continue
        vr = r.normal(0, .25 * vm); P = T.path(dl, va, vb, ts, vr=vr, R=Rs) + [x, y]; v = geom.linear(ts, P, tref); sp = float(np.hypot(*v))
        if not 6 <= sp <= 18: continue
        tried += 1; X = P.reshape(len(t), 3, 2); q = np.stack(f(X[:, :, 0], X[:, :, 1]), -1); XA = X + [M.OX, 0]
        iny = (X[:, 1, 1] > 0) & (X[:, 1, 1] < 2047); oA = (XA[:, 1, 0] <= 2047) & iny; oB = (X[:, 1, 0] > 860) & (q[:, 1, 0] >= 0) & iny
        if oA.mean() < share or oB.mean() < share: continue
        V = r.uniform(*mags); fl = 10 ** (-.4 * (V - VT - ZP))
        for c, (Z, on, k) in enumerate(((XA, oA, a), (q, oB, b))):
            m = np.where((Z[:, 1, 0] > -5) & (Z[:, 1, 0] < 2053) & (X[:, 1, 1] > -5) & (X[:, 1, 1] < 2053) & ((X[:, 1, 0] < 800) if c == 0 else (X[:, 1, 0] > 860)))[0]
            if not len(m): continue
            pm = np.clip(Z[m, 1].mean(0), 0, 2047); A = prf.model(sec, cam, k, *pm); ce = np.rint(Z[m, 1]).astype(int); K = sum(prf.stamp(A, Z[m, j, 0] - ce[:, 0], Z[m, j, 1] - ce[:, 1]) for j in range(3)) / 3
            for i, (cx, cy), z in zip(m, ce, K): add[c].setdefault(int(i), []).append((cx, cy, (fl * z).astype('f4')))
        out.append(dict(x=float(x), y=float(y), va=float(va), vb=float(vb), vr=float(vr), vx=float(v[0]), vy=float(v[1]), rate=sp, delta=float(dl), r=float(rh), V=float(V), fA=float(oA.mean()), fB=float(oB.mean()), frac=float(oA.mean() + oB.mean()), lat=float(T.lat)))
    print(f'{n} crossing tracks from {tried} random tracks with their middle in the strip ({100*n/tried:.0f}%)', flush=True)
    if write:
        for d, L, kk in ((da, add[0], ka), (db, add[1], kb)):
            m = json.load(open(d / 'meta.json')); s0, s1 = m['strip']; S = np.load(d / 'cube.npy', mmap_mode='r'); C = np.lib.format.open_memmap(d / dst, mode='w+', dtype='f2', shape=S.shape)
            for lo in range(0, len(S), 32): C[lo:lo + 32, :, s0:s1] = S[lo:lo + 32, :, s0:s1]
            for i, l in L.items():
                ib = m['bins'][kk[i]]['bin']; z = np.zeros((2072, 2072), 'f4')
                for cx, cy, k in l: z[cy + 7:cy + 18, cx + 7:cx + 18] += k
                C[ib, :, s0:s1] = np.array(C[ib, :, s0:s1], 'f4') + z[12:2060, 12 + s0:12 + s1]
            C.flush(); del C
    json.dump(dict(n=n, tried=tried, inj=out), open(o / f'inj{dst[8:-4]}.json', 'w')); return out
