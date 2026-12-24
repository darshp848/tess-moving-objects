"""Stream one chip, keep only a strip of columns next to the gap.  python -m gap.load SECTOR CAM CCD X0 X1 [conn]
Same steps as search/load.py (whole frame is read, same background and reference), but cube.npy
holds columns X0..X1 only. At most 4 connections at once."""
import sys, json, time, re, numpy as np
from pathlib import Path
from datetime import datetime
from search import load as L
ROOT = L.ROOT.parent / 'data' / 'gap'
_r = {}


def strip(f, s0, s1):
    """Columns s0..s1 of a cube file, whether it holds the whole chip (first runs) or only the strip."""
    A = np.load(f, mmap_mode='r'); return A[:, :, s0:s1] if A.shape[2] == 2048 else A


def one(d, b, ks, x0, x1):
    if d not in _r: _r[d] = np.load(Path(d) / 'ref.npy'), np.lib.format.open_memmap(Path(d) / 'cube.tmp.npy', mode='r+')
    ref, cube = _r[d]; acc = 0; ts = []; bg = 0; nz = []
    for key in ks:
        info, A, _ = L.grab(key)
        if A is None: continue
        D = A - ref; g = L.smooth_bg(D); D -= L.expand(g); acc = acc + D[:, x0:x1]; bg = bg + g; ts.append(info['btjd']); nz.append(float(1.4826 * np.median(abs(D[::8, ::8]))))
    m = len(ts)
    if not m: return b, None, len(ks)
    cube[b] = np.clip(acc / m, -6e4, 6e4); g = bg / m
    return b, dict(bin=b, btjd=float(np.mean(ts)), n=m, bg=float(np.median(g)), bgmax=float(g.max()), noise=float(np.median(nz))), len(ks)


def chunk(d, todo, x0, x1): return [one(d, b, k, x0, x1) for b, k in todo]


def main(sec, cam, ccd, x0, x1, W=4, hours=1.0):
    d = ROOT / f's{sec:04}_{cam}_{ccd}'; d.mkdir(parents=True, exist_ok=True)
    if (d / 'meta.json').exists(): return d
    t0 = time.time(); keys = L.frames(sec, cam, ccd); n = len(keys); assert n > 200
    mid = next(x for x in (L.grab(keys[j]) for j in range(n // 3, n)) if x[1] is not None); np.save(d / 'ref.npy', mid[1]); h = mid[2]
    T = np.array([datetime.strptime(re.search(r'tess(\d{13})-', k)[1], '%Y%j%H%M%S').timestamp() / 86400 for k in keys])
    grp = np.floor((T - T[0]) / (hours / 24) + .25).astype(int); bins = [np.where(grp == g)[0] for g in np.unique(grp)]
    np.lib.format.open_memmap(d / 'cube.tmp.npy', mode='w+', dtype='f2', shape=(len(bins), 2048, x1 - x0)).flush()
    from multiprocessing import get_context
    from concurrent.futures import ProcessPoolExecutor, as_completed
    out = [None] * len(bins); done = 0
    with ProcessPoolExecutor(W, mp_context=get_context('spawn')) as p:
        for i, f in enumerate(as_completed([p.submit(chunk, str(d), [(b, [keys[j] for j in bins[b]]) for b in range(c, min(c + 6, len(bins)))], x0, x1) for c in range(0, len(bins), 6)])):
            for b, o, k in f.result(): out[b] = o; done += k
            if i % 8 == 0: print(f'{time.time()-t0:.0f}s frames {done}/{n}', flush=True)
    (d / 'cube.tmp.npy').rename(d / 'cube.npy')
    json.dump(dict(sector=sec, cam=cam, ccd=ccd, hours=hours, frames=n, strip=[x0, x1], seconds=time.time() - t0, bins=[o for o in out if o], wcs=h.tostring(sep='\n')), open(d / 'meta.json', 'w'))
    print('loaded', d.name, len(bins), 'bins', f'{time.time()-t0:.0f}s', flush=True); return d


if __name__ == '__main__': main(*map(int, sys.argv[1:]))
