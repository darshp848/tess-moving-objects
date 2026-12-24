"""Old and new loader on single bins of 10-minute and 200-second sectors (one connection).  python -m speed.test_load DIR"""
import search, sys, time, json, numpy as np
from pathlib import Path
from search import load, fast
d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
for sec, cam, ccd, n in ((33, 1, 3, 6), (61, 1, 4, 18), (2, 1, 3, 2)):
    days = [x for y in load.ls(f'tess/public/ffi/s{sec:04}/', '/') for x in load.ls(y, '/')]; K = [k for k in load.ls(f'{days[3]}{cam}-{ccd}/') if k.endswith('ffic.fits')][:2 * n + 1]
    ref = load.grab(K[-1])[1]; np.save(d / 'ref.npy', ref); T = np.lib.format.open_memmap(d / 'cube.tmp.npy', mode='w+', dtype='f2', shape=(2, 2048, 2048)); T.flush(); load._ref.clear(); C = np.empty((2, 2048, 2048), 'f2'); t = [0, 0]
    for b in range(2):
        a = time.time(); o = load.one_bin(str(d), b, K[b * n:(b + 1) * n]); e = time.time(); q = fast.one_bin(ref, C, b, K[b * n:(b + 1) * n]); t[0] += e - a; t[1] += time.time() - e
        print(f'S{sec} {cam}-{ccd} bin {b} of {n} frames: cube equal', np.array_equal(load._ref[str(d)][1][b], C[b]), 'bin record equal', o[1] == q[1], o[1] and {k: round(v, 3) for k, v in o[1].items()})
    print('   seconds with download, one connection: old %.1f new %.1f' % tuple(t), flush=True)
