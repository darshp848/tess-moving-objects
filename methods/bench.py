"""Common test bench. One injected cube, cleaned once; search variants are compared on it.

python -m methods.bench make DIR      cube_inj -> N_fast_m, D_fast_m with a fixed injection set (seed 11)
"""
import json, sys, time, search, numpy as np   # search first: it sets one BLAS thread
from pathlib import Path
from search import inject, clean, geom, stack
from search.load import get_wcs
TAG = '_m'


def make(d, seed=11, nfaint=256, mags=(21., 22.5), src='cube.npy', tag=TAG):
    """Faint injections everywhere, then one V 18.5 mover in every second tile (checkerboard)."""
    d = Path(d); a = inject.run(d, 'fast', nfaint, seed=seed, mags=mags, src=src, dst='cube_a.npy')
    b = inject.run(d, 'fast', 1500, seed=seed + 1, mags=(18.5, 18.501), src='cube_a.npy', dst='cube_b.npy')
    # choose one bright mover per bright tile, then inject only those
    keep = {}
    for o in b:
        k = (int(o['x']) // 256, int(o['y']) // 256)
        if sum(k) % 2 == 0 and k not in keep: keep[k] = o
    (d / 'cube_b.npy').unlink(); only(d, list(keep.values()), 'cube_a.npy'); (d / 'cube_a.npy').rename(d / f'cube{tag}.npy')
    json.dump(dict(faint=a, bright=list(keep.values())), open(d / f'inj{tag}.json', 'w')); print(len(a), 'faint', len(keep), 'bright')
    clean.run(d, 'fast', f'cube{tag}.npy', 4, tag)


def only(d, L, f, width=1., amp=None):
    """Add the listed orbits to cube f in place. width: PRF scale factor. amp(t): relative flux."""
    from search import prf
    from scipy.ndimage import affine_transform
    meta = json.load(open(d / 'meta.json')); w = get_wcs(meta); b = meta['bins']; t = np.array([q['btjd'] for q in b]); tref = (t[0] + t[-1]) / 2; obs = geom.observer(t)
    C = np.lib.format.open_memmap(d / f, mode='r+'); sub = (np.arange(3) - 1) / 3 * meta['hours'] / 24; ts = (t[:, None] + sub).ravel(); Rs = obs(ts); add = {}
    for o in L:
        T = geom.Tile(w, o['x'], o['y'], t, obs, tref); X = (T.path(o['delta'], o['va'], o['vb'], ts, vr=o['vr'], R=Rs) + [o['x'], o['y']]).reshape(len(t), 3, 2)
        A = prf.model(meta['sector'], meta['cam'], meta['ccd'], o['x'], o['y'])
        if width != 1: c = (np.array(A.shape) - 1) / 2; A = affine_transform(A, np.eye(2) / width, c - c / width, order=1); A = A / A.sum() * 81
        fl = 10 ** (-.4 * (o['V'] - inject.VT - inject.ZP)); c = np.rint(X[:, 1]).astype(int); K = sum(prf.stamp(A, X[:, k, 0] - c[:, 0], X[:, k, 1] - c[:, 1]) for k in range(3)) / 3
        if amp is not None: K = K * amp(t, o)[:, None, None]
        for i in range(len(t)):
            if 5 <= c[i, 0] < 2043 and 5 <= c[i, 1] < 2043: add.setdefault(b[i]['bin'], []).append((*c[i], (fl * K[i]).astype('f4')))
    for i, q in add.items():
        z = np.array(C[i], 'f4')
        for cx, cy, k in q: z[cy - 5:cy + 6, cx - 5:cx + 6] += k
        C[i] = z
    C.flush()


if __name__ == '__main__': make(sys.argv[2])
