"""Compare star-subtraction settings with injections: mean S/N along the true tracks inside a strip."""
import sys, json, itertools, numpy as np, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from . import clean, geom, inject, prf
from .stack import Field, noise
from .clib import direct


def go(d, mode, confs, rows=(768, 896), nin=500, V=20.5):
    d = Path(d); meta = json.load(open(d / 'meta.json')); P = prf.raw(meta['sector'], meta['cam'], meta['ccd'])
    inj = inject.run(d, mode, nin, seed=7, mags=(V, V + 1e-3)); bins = clean.groups(meta, clean.CFG[mode]['hours'])
    b = meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins], open(d / f't_{mode}.json', 'w'))
    for name, c in confs:
        clean.CFG[mode].update(c); t0 = time.time()
        for q in 'ND': np.lib.format.open_memmap(d / f'{q}_{mode}.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
        np.lib.format.open_memmap(d / f'norm_{mode}.npy', mode='w+', dtype='f4', shape=(16, 16))
        with ProcessPoolExecutor(2) as p: list(p.map(clean.work, [(str(d), y, mode, None, bins, 'cube_inj.npy') for y in rows]))
        tc = time.time() - t0; F = Field(d, mode); zs = []; Dm = 0; tref = F.tref; r = np.random.default_rng(3); n0 = []
        for o in inj:
            T = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, (b[0]['btjd'] + b[-1]['btjd']) / 2)
            q = np.array(T.path(o['delta'], o['va'], o['vb'], vr=o['vr'])) + [o['x'], o['y']]
            in_ = (q[:, 1] > rows[0] + 1) & (q[:, 1] < rows[-1] + clean.BLK - 2) & (q[:, 0] > 1) & (q[:, 0] < 2045)
            if in_.sum() < .3 * len(F.t): continue
            sh = np.r_[0, r.uniform(-1, 1, 24) * 300]; sy = np.r_[0, r.uniform(rows[0] + 2, rows[-1] + 125, 24) - q[in_, 1].mean()]
            Q = q[None] + np.c_[sh, sy][:, None]; a, w = direct(F.N, F.D, Q[:, :, 0], Q[:, :, 1], F.g, 8, clean.UN, clean.UD)
            z = a.sum(1) / np.sqrt(np.maximum(w.sum(1), 1)); zs.append(z[0] / np.sqrt(in_.mean())); n0 += list(z[1:][w[1:].sum(1) > 60])
        n0 = np.array(n0); sd = 1.4826 * np.median(abs(n0 - np.median(n0))); zs = np.array(zs) / sd
        print(f'{d.name} {name:28s} n {len(zs)} S/N quartiles {np.percentile(zs, [25, 50, 75]).round(2)} mean {zs.mean():.2f} noise {sd:.2f} tail>5 {(abs(n0)/sd>4.5).mean():.4f} {tc:.0f}s', flush=True)


if __name__ == '__main__':
    base = {k: clean.CFG[sys.argv[2]][k] for k in ('npc', 'knot', 'clip')}; C = [('base', base)]
    for a in sys.argv[3:]: C.append((a, {**base, **{k: (int(v) if k == 'npc' else float(v)) for k, v in (z.split('=') for z in a.split(','))}}))
    go(sys.argv[1], sys.argv[2], C)
