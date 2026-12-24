"""Stages of the pilot for one boundary.  python -m gap.run SECTOR CAM A B STAGE...   (join, inj1, inj2, rev, shK, real)
Every stage is skipped if its result exists; results go to results/chip-gap/."""
import json, sys, time, numpy as np
from pathlib import Path
from . import clean, mosaic as M, inject, find
OUT = Path(__file__).resolve().parent.parent / 'results' / 'chip-gap'


def save(f, o): OUT.mkdir(parents=True, exist_ok=True); json.dump(o, open(OUT / f, 'w'), default=float)


def slim(h): return {k: (round(h[k], 3) if isinstance(h[k], float) else h[k]) for k in ('x', 'y', 'vx', 'vy', 'delta', 'va', 'vb', 'tx', 'ty', 'u', 'z', 'z0loc', 'rough', 'chi', 'dof', 'nseg', 'npos', 'rest', 'seg', 'segd', 'chip', 'share', 'good', 'strip', 'cross') if k in h} | {k: h[k] for k in ('va', 'vb')}


def counts(H): return {str(z): sum(h['cross'] and h['z'] >= z for h in H) for z in (6.5, 6.75, 7, 7.25, 7.5, 7.75, 8, 8.5, 9)}


def main(sec, cam, a, b, stages):
    nm = f's{sec:04}_{cam}_{a}{b}'; o = M.ROOT / nm; D = [M.ROOT / f's{sec:04}_{cam}_{k}' for k in (a, b)]; t0 = time.time()
    for s in stages:
        f = f'{nm}_{s}.json'
        if (OUT / f).exists() or (s == 'join' and (o / 'joined').exists()): print('have', f); continue
        if s == 'join':
            for d in D:
                if not (d / 'done').exists(): clean.run(d); (d / 'done').touch()
            M.run(sec, cam, a, b); (o / 'joined').touch(); [(d / f'{q}.npy').unlink() for d in D for q in 'nd']
        elif s[:3] == 'inj':
            k = int(s[3:]); t = f'_i{k}'; I = inject.run(sec, cam, a, b, seed=k, dst=f'cube_inj{t}.npy')
            for d in D: clean.run(d, f'cube_inj{t}.npy', t); (d / f'cube_inj{t}.npy').unlink()
            M.run(sec, cam, a, b, t)
            for d in D: [(d / f'{q}{t}.npy').unlink() for q in 'nd']
            find.search(o, t, (1,)); H = find.table(o, t); C = [h for h in H if h['cross']]; res = dict(inj=I, z=find.match(I, C).tolist(), zany=find.match(I, H).tolist())
            for w in 'AB':        # the survey's rule on the same images, one chip at a time
                t2 = find.one_chip(o, t, w); find.search(o, t2, (1,)); Q = [h for h in find.table(o, t2, cut={}) if h['good'] and (h['x'] <= M.EDGE if w == 'A' else h['x'] >= 886)]; res['only' + w] = find.match(I, Q).tolist(); find.drop(o, t2)
            res['peaks'] = [slim(h) for h in C if h['z'] >= 6.5]; save(f, res); find.drop(o, t); z = np.array(res['z']); s1 = np.maximum(res['onlyA'], res['onlyB']); print('INJ found joined', (z >= find.ZT).sum(), 'one chip', (s1 >= 7.5).sum(), 'of', len(I))
        elif s == 'rev':
            find.search(o, '', (-1,)); H = find.table(o, '', -1); save(f, dict(count=counts(H), peaks=[slim(h) for h in H if h['z'] >= 6.5])); print('REV', counts(H))
        elif s[:2] == 'sh':
            k = int(s[2:]); t = f'_sh{k}'; p = find.shuffle(o, t, 100 * k + sec); find.search(o, t, (1,)); H = find.table(o, t); save(f, dict(order=p, count=counts(H), peaks=[slim(h) for h in H if h['z'] >= 6.5 and h['cross']])); print('SHUFFLE', p, counts(H)); find.drop(o, t); [q.unlink() for q in o.glob(f'peaks_fast{t}_*')]
        elif s == 'real':
            find.search(o, '', (1,)); H = find.table(o); save(f, dict(count=counts(H), peaks=[slim(h) for h in H if h['z'] >= 6.5])); print('REAL', counts(H))
        print(f'{nm} {s} done {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__': main(*map(int, sys.argv[1:5]), sys.argv[5:])
