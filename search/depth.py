"""Per-field depth: expected S/N of V = 20.5 injections (made before star subtraction) along their true tracks,
in two strips of 128 rows, scaled to a full track. V at any S/N level follows from flux scaling."""
import json, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from . import clean, geom, inject, prf
from .stack import Field
from .clib import direct


def run(d, mode='fast', rows=(512, 1408), nin=700, V=20.5, seed=7, procs=2):
    d = Path(d); meta = json.load(open(d / 'meta.json')); from . import fast; quick = fast.on('depth'); inj = inject.run(d, mode, nin, seed=seed, mags=(V, V + 1e-3), stamps=rows if quick else None); inj, add = inj if quick else (inj, None); bins = clean.groups(meta, clean.CFG[mode]['hours']); b = meta['bins']
    for q in 'ND': np.lib.format.open_memmap(d / f'{q}_{mode}_dep.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
    np.lib.format.open_memmap(d / f'norm_{mode}_dep.npy', mode='w+', dtype='f4', shape=(16, 16))
    if quick: fast.depth_clean(d, mode, add, rows, bins)
    else:
      with ProcessPoolExecutor(procs) as p: list(p.map(clean.work, [(str(d), y, mode, '_dep', bins, 'cube_inj.npy') for y in rows]))
    F = Field(d, mode, '_dep'); r = np.random.default_rng(3); out = []; n0 = []; tr = (b[0]['btjd'] + b[-1]['btjd']) / 2
    for o in inj:
        T = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr); q = T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
        for y0 in rows:
            i = (q[:, 1] > y0 + 1) & (q[:, 1] < y0 + clean.BLK - 2) & (q[:, 0] > 1) & (q[:, 0] < 2045)
            if i.mean() < .3: continue
            sh = np.r_[0, r.uniform(-300, 300, 24)]; sy = np.r_[0, r.uniform(y0 + 2, y0 + clean.BLK - 3, 24) - q[i, 1].mean()]; Q = q[None] + np.c_[sh, sy][:, None]
            # only the bins inside this strip
            Q[:, ~i] = -99; a, w = direct(F.N, F.D, Q[:, :, 0], Q[:, :, 1], F.g, 8, clean.UN, clean.UD)
            if w[0].sum() < 20: continue
            z = a.sum(1) / np.sqrt(np.maximum(w.sum(1), 1)); out.append((o['rate'], z[0] / np.sqrt(i.mean()))); n0 += list(z[1:][w[1:].sum(1) > 40])
    n0 = np.array(n0); sd = 1.4826 * np.median(abs(n0 - np.median(n0))); A = np.array(out); A[:, 1] /= sd; lo, hi = geom.REPORT[mode]; e = np.linspace(lo, hi, 4)
    res = dict(V=V, n=len(A), noise=float(sd), sn=np.percentile(A[:, 1], [10, 25, 50, 75, 90]).round(2).tolist(),
               by_rate=[[round(float(a), 1), round(float(c), 1), round(float(np.median(A[(A[:, 0] >= a) & (A[:, 0] < c), 1])), 2)] for a, c in zip(e, e[1:]) if ((A[:, 0] >= a) & (A[:, 0] < c)).any()],
               all=A.round(2).tolist())
    for f in [f'N_{mode}_dep.npy', f'D_{mode}_dep.npy', f'norm_{mode}_dep.npy', 'cube_inj.npy']: (d / f).unlink(missing_ok=quick)
    return res


if __name__ == '__main__':
    import sys; q = run(*sys.argv[1:3]); q.pop('all'); print(q)
