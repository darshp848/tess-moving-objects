"""What z should a source of peak A's brightness reach at the place of peak B in another sector?
Copies of each peak's motion are injected near the peak (before star subtraction), and z is read on the injected track.
python -m methods.expected DIR RESULT.json X Y MODE V   prints z for magnitude V; brightness scales linearly."""
import search, json, shutil, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import clean, geom, stack
from methods.bench import only


def job(a): clean.CFG[a[2]].update(premask=0, grow=1.); clean.work(a)


if __name__ == '__main__':
    d = Path(sys.argv[1]); X, Y, mode, V = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], float(sys.argv[6]); h = min((h for h in json.load(open(sys.argv[2]))['peaks']['fwd']), key=lambda h: np.hypot(h['x'] - X, h['y'] - Y)); print('peak', h['x'], h['y'], 'z', round(h['z'], 2))
    r = np.random.default_rng(4); P = []
    while len(P) < 40:
        x, y = h['x'] + r.uniform(-330, 330), h['y'] + r.uniform(-130, 130)
        if not (60 < x < 1980 and 12 < y < 2036) or abs(y - h['y']) < 9 and abs(x - h['x']) < 110: continue
        if any(abs(y - q['y']) < 9 and abs(x - q['x']) < 110 for q in P): continue
        P.append(dict(x=x, y=y, delta=h['delta'], va=h['va'], vb=h['vb'], vr=0., V=V))
        if len(P) > 200: break
    meta = json.load(open(d / 'meta.json')); b = meta['bins']; bins = clean.groups(meta, clean.CFG[mode]['hours']); shutil.copyfile(d / 'cube.npy', d / 'cube_x.npy'); only(d, P, 'cube_x.npy'); tr = (b[0]['btjd'] + b[-1]['btjd']) / 2
    json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins], open(d / f't_{mode}.json', 'w')); rows = sorted({int(np.clip(h['y'] + k, 0, 2047)) // 128 * 128 for k in (-131, 0, 131)}); out = {}
    for tag, src in (('_x', 'cube_x.npy'), ('_0', 'cube.npy')):
        for q in 'ND': np.lib.format.open_memmap(d / f'{q}_{mode}{tag}.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
        np.lib.format.open_memmap(d / f'norm_{mode}{tag}.npy', mode='w+', dtype='f4', shape=(16, 16))
        with ProcessPoolExecutor(3) as p: list(p.map(job, [(str(d), y, mode, tag, bins, src) for y in rows]))
        F = stack.Field(d, mode, tag); Q = []
        for o in P + [dict(P[0], x=h['x'], y=h['y'])]: Q.append(geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr).path(o['delta'], o['va'], o['vb']) + [o['x'], o['y']])
        Q = np.array(Q); a, w, z = stack.score(F, Q[..., 0], Q[..., 1]); R = np.array([Q[r.integers(len(P))] + [r.uniform(-60, 60), r.uniform(-9, 9)] for _ in range(1500)]); n = stack.score(F, R[..., 0], R[..., 1]); k = n[1].sum(1) > 0
        if tag == '_0': m = np.median(n[2][k]); sd = 1.4826 * np.median(abs(n[2][k] - m)); out['sd0'] = sd, m
        out[tag] = z, w.sum(1)
    sd, m = out['sd0']; zx = (out['_x'][0] - m) / sd; z0 = (out['_0'][0] - m) / sd; D = out['_x'][1]; g = (D[:-1] > .3 * D[-1]); e = zx[:-1][g]
    print(f'on the peak itself: z {z0[-1]:.2f}, weight {D[-1]:.0f}. Copies at V {V}: n {g.sum()}, mean z {e.mean():.2f}, spread {e.std():.2f}, scaled to the weight of the peak {np.mean(e*np.sqrt(D[-1]/D[:-1][g])):.2f}; the same tracks without injection: mean {z0[:-1][g].mean():.2f}, spread {z0[:-1][g].std():.2f}; noise unit {sd:.2f}')
    print('copies minus empty:', np.round((zx - z0)[:-1][g], 1).tolist())
    for q in d.glob('*_x.npy'): q.unlink()
    for q in d.glob('*_0.npy'): q.unlink()
