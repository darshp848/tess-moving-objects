"""Test 29: S/N of injections against the depth of the asteroid mask. TESS_MASK_V=.. python -m methods.masktest DIR"""
import search, json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import stack, geom, clean
ROWS = (256, 1024, 1664)
def w_(a): clean.work(a)
if __name__ == '__main__':
    v = os.environ['TESS_MASK_V']; d = Path(sys.argv[1]); meta = json.load(open(d / 'meta.json')); b = meta['bins']; bins = clean.groups(meta, 1)
    for q in 'ND': np.lib.format.open_memmap(d / f'{q}_fast_t.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
    np.lib.format.open_memmap(d / 'norm_fast_t.npy', mode='w+', dtype='f4', shape=(16, 16)); json.dump([q['btjd'] for q in b], open(d / 't_fast.json', 'w'))
    with ProcessPoolExecutor(3) as p: list(p.map(w_, [(str(d), y, 'fast', '_t', bins, 'cube_t.npy') for y in ROWS]))
    F = stack.Field(d, 'fast', '_t'); I = json.load(open(d / 'inj_t.json')); tr = (b[0]['btjd'] + b[-1]['btjd']) / 2; r = np.random.default_rng(3); out = {}; n0 = []
    for m, o in enumerate(I):
        q = None
        for y0 in ROWS:
            if abs(o['y'] - y0 - 64) > 400: continue
            if q is None: q = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr).path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
            i = (q[:, 1] > y0 + 1) & (q[:, 1] < y0 + 126) & (q[:, 0] > 1) & (q[:, 0] < 2045)
            if i.mean() < .4: continue
            Q = q[None] + np.c_[np.r_[0, r.uniform(-300, 300, 40)], np.r_[0, r.uniform(y0 + 2, y0 + 125, 40) - q[i, 1].mean()]][:, None]; Q[:, ~i] = -99; a, w, z = stack.score(F, Q[..., 0], Q[..., 1]); out[f'{m}_{y0}'] = float(z[0] / np.sqrt(i.mean())); n0 += list(z[1:][w[1:].sum(1) > 40])
    n0 = np.array(n0); m = np.median(n0); u = 1.4826 * np.median(abs(n0 - m)); out = {k: float((z - m) / u) for k, z in out.items()}; json.dump(out, open(f'/home/user/runs/mask{v}.json', 'w')); D = np.array(F.D[:, 256:384:4, ::8])
    print('mask V', v, 'pieces', len(out), 'median S/N %.2f' % np.median(list(out.values())), 'noise unit %.3f, median %.3f' % (u, m), 'beyond +4: %.1fe-4, -4: %.1fe-4, +3: %.2fe-3, -3: %.2fe-3' % ((n0 > m + 4 * u).mean() * 1e4, (n0 < m - 4 * u).mean() * 1e4, (n0 > m + 3 * u).mean() * 1e3, (n0 < m - 3 * u).mean() * 1e3), 'share without weight %.3f' % (D == 0).mean())
