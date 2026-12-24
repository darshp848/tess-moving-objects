import search, json, sys, time, numpy as np
from pathlib import Path
from search import inject, clean, stack, geom, cuts
MODE = sys.argv[1] if len(sys.argv) > 1 else 'slow'; d = Path(sys.argv[2] if len(sys.argv) > 2 else 'data/s0019_1_2'); O = Path('/home/user/runs/floor' + ('' if MODE == 'slow' else '_fast') + ('' if len(sys.argv) < 3 else '_' + d.name))
def init(d_, m, t, f): stack.init(d_, m, t); stack.FLOOR = f; stack.FLOORS = dict(fast=f, slow=f)
def search_(floor):
    from multiprocessing import get_context
    from concurrent.futures import ProcessPoolExecutor
    o = O / f'{floor}.json'
    if o.exists(): return json.load(open(o))
    t0 = time.time()
    with ProcessPoolExecutor(3, mp_context=get_context('spawn'), initializer=init, initargs=(str(d), MODE, '_f', floor)) as p: R = dict(p.map(stack.job, [(x, y, (1, -1), 400 if MODE == 'slow' else 1500) for y in range(0, 2048, 256) for x in range(0, 2048, 256)]))
    r = {str(s): {k: v[s] for k, v in R.items()} for s in (1, -1)}; r['time'] = time.time() - t0; json.dump(r, open(o, 'w')); return r
if __name__ == '__main__':
    O.mkdir(exist_ok=True); clean.CFG[MODE].update(premask=0, grow=1.)
    if not (O / 'inj.json').exists():
        I = inject.run(d, MODE, 400, seed=91, mags=(21.2, 22.3) if MODE == 'slow' else (21.6, 22.7), dst='cube_f.npy'); clean.run(d, MODE, 'cube_f.npy', 4, '_f'); (d / 'cube_f.npy').unlink(); json.dump(I, open(O / 'inj.json', 'w'))
    I = json.load(open(O / 'inj.json')); F = stack.Field(d, MODE, '_f'); b = F.meta['bins']; tr = (b[0]['btjd'] + b[-1]['btjd']) / 2; R = {f: search_(f) for f in ((6.0,) if MODE == 'fast' and len(sys.argv) > 2 else (6.0, 5.0) if len(sys.argv) > 2 else (6.0, 5.5, 5.0, 4.5) if MODE == 'slow' else (6.0, 5.5, 5.2))}; Z = []; P = R[6.0]['1']
    for o in I:
        q = (geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr).path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']])[None]; v = P[f"{min(int(o['x'])//256,7)*256}_{min(int(o['y'])//256,7)*256}"]; Z.append((stack.score(F, q[..., 0], q[..., 1])[2][0] - v['mean']) / np.interp(o['rate'], np.linspace(*F.cfg['rate'], 5), v['sd']))
    Z = np.array(Z)
    for f, r in R.items():
        z = inject.match(I, r['1'], MODE, 6.5, need=lambda h, v: cuts.good(h, mode=MODE)); D = lambda t: len({(round(h['x'] / 8), round(h['y'] / 8)) for v in r['-1'].values() for h in v['hits'] if h['z'] >= t and cuts.good(h, mode=MODE)}); c = lambda a, b_: f"{((Z >= a) & (Z < b_) & (z > 0)).sum()}/{((Z >= a) & (Z < b_)).sum()}"
        print('floor', f, 'found with true z 6-6.5', c(6, 6.5), '6.5-7', c(6.5, 7), '7-7.5', c(7, 7.5), '7.5-8.5', c(7.5, 8.5), 'over 8.5', c(8.5, 99), '| reversed places over 6.5, 7, 7.5:', D(6.5), D(7), D(7.5), '| %.0f s' % r['time'], 'refined per tile', round(np.mean([v['npeak'] for v in r['1'].values()]), 1), flush=True)
