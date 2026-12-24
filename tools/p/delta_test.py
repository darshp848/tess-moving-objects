"""How good is the distance that the search fits inside one sector? Injections (random bound orbits, random radial speed, off the grid) in a loaded cube.
python tools/p/delta_test.py run DIR MODE     500 injections of V 20.75 to 22.25 through the unchanged clean and search
python tools/p/delta_test.py show DIR...      fitted against true distance"""
import json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def run(d, mode):
    from search import inject, clean, stack
    inject.run(d, mode, 500, seed=77, mags=(20.75, 22.25)); clean.run(d, mode, 'cube_inj.npy', tag='_inj'); stack.run(d, mode, signs=(1,), tag='_inj')
    for f in (f'N_{mode}_inj.npy', f'D_{mode}_inj.npy', 'cube_inj.npy'): (Path(d) / f).unlink()


def pairs(d, mode):
    from search import cuts
    I = json.load(open(f'{d}/inj_{mode}.json')); P = json.load(open(f'{d}/peaks_{mode}_inj_fwd.json')); H = [h for v in P.values() for h in v['hits'] if h['z'] >= 6.5 and cuts.good(h, mode=mode)]; out = []
    for o in I:
        q = [h for h in H if np.hypot(h['x'] - o['x'], h['y'] - o['y']) < 3 and np.hypot(h['vx'] - o['vx'], h['vy'] - o['vy']) < .5]
        if q and o['frac'] >= .5: h = max(q, key=lambda h: h['z']); out.append((h['z'], h['delta'], o['delta'], o['rate'], o['vr'] / np.sqrt(2 * 2.9591e-4 / o['r'])))
    return np.array(out)


if __name__ == '__main__':
    if sys.argv[1] == 'run': run(*sys.argv[2:4]); sys.exit()
    for d in sys.argv[2:]:
        for mode in ('fast', 'slow'):
            if not Path(f'{d}/peaks_{mode}_inj_fwd.json').exists(): continue
            A = pairs(d, mode); L = np.log(A[:, 1] / A[:, 2]); print(d, mode, len(A), 'recovered')
            for lo, hi in ((6.5, 7.5), (7.5, 9), (9, 12), (12, 20), (20, 99)):
                for dl, dh in (((4, 12), (12, 33)) if mode == 'fast' else ((20, 45), (45, 161))):
                    k = (A[:, 0] >= lo) & (A[:, 0] < hi) & (A[:, 2] >= dl) & (A[:, 2] < dh)
                    if k.sum() > 4: print(f'  z {lo}-{hi}, true distance {dl}-{dh} au: n {k.sum()}, ln(fitted/true) median {np.median(L[k]):+.2f}, 68% within {np.percentile(abs(L[k]), 68):.2f}, 95% within {np.percentile(abs(L[k]), 95):.2f}')
