"""Second pass: blank the refined track of every strong peak, then search the touched tiles again.
python -m methods.mask DIR TAG_IN TAG_OUT PEAKSDIR OUTDIR [z=15] [radius=5]"""
import search, json, shutil, sys, numpy as np
from pathlib import Path
from search import stack
from methods.compare import uniq


def blank(d, a, b, peaks, zmin=15., rad=5):
    d = Path(d)
    for q in 'ND': shutil.copyfile(d / f'{q}_fast{a}.npy', d / f'{q}_fast{b}.npy')
    F = stack.Field(d, 'fast', b); A = [np.load(d / f'{q}_fast{b}.npy', mmap_mode='r+') for q in 'ND']; yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]; m = xx**2 + yy**2 <= rad * rad; T = set(); L = uniq(peaks, zmin)
    for h in L:
        t = F.tile(int(np.clip(h['x'], 0, 2047)) // 256 * 256, int(np.clip(h['y'], 0, 2047)) // 256 * 256)
        # the hit's orbit is defined for the tile it was found in
        t = F.tile(*h['tile']); q = np.rint(t.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]).astype(int)
        for k, (x, y) in enumerate(q):
            X, Y = x + xx[m], y + yy[m]; o = (X >= 0) & (X < 2048) & (Y >= 0) & (Y < 2048)
            for B in A: B[k, Y[o], X[o]] = 0
        for x0 in range(0, 2048, 256):
            for y0 in range(0, 2048, 256):
                if (abs(q[:, 0] - x0 - 128) < 128 + 60).any() and (abs(q[:, 1] - y0 - 128) < 188).any(): T.add((x0, y0))
    for B in A: B.flush()
    return L, sorted(T)


if __name__ == '__main__':
    d, a, b, p, o = sys.argv[1:6]; z = float(sys.argv[6]) if len(sys.argv) > 6 else 15.; P = json.load(open(Path(p) / f'peaks_fast{a}_fwd.json'))
    for k, v in P.items():
        for h in v['hits']: h['tile'] = tuple(map(int, k.split('_')))
    L, T = blank(d, a, b, P, z); print('blanked', len(L), 'tracks, tiles to search again', len(T), flush=True); Path(o).mkdir(exist_ok=True, parents=True)
    stack.run(d, 'fast', only=T, tag=b, top=int(sys.argv[7]) if len(sys.argv) > 7 else 50, out=o)
