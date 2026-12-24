"""Control experiment on one field: the same search on images whose time blocks are shuffled.

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python -u -m review.reversed.shuffle SECTOR CAM CCD [nslow] [nfast]

The cleaned cubes N and D (after star subtraction and matched filter) are cut into 8 blocks with the same number of
bins. The blocks are put in a new random order (no block stays in its place, no two neighbours stay together); the
order of the bins inside a block is kept and every bin is used exactly once.
(First design, kept in <field>_first_design.json: blocks of equal time. Blocks next to the orbit gap have fewer bins, so
some bins were used twice when such a block was moved to a longer slot. Repeated bins raise the counts; do not use it.) A source that moves for a month no longer adds up along its track, but anything that drifts one way
inside a few days (star residue with pointing drift, scattered light) is still there. Forward and reversed searches,
cuts, local S/N and duplicate removal are the survey's own code (search/stack.py, search/report.py), unchanged.
Results: /home/user/work-r/reversed/shuffle/<field>.json, one entry per run, written after every run (resumable).
"""
import sys, json, time, shutil, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from search import load, clean, stack, report
OUT = Path('/home/user/work-r/reversed/shuffle'); OUT.mkdir(exist_ok=True)
THR = (6.5, 7.0, 7.5)


def counts(R):
    o = {}
    for n, H in R.items():
        o[n] = dict(good={str(t): int(sum(h['good'] and h['z'] >= t for h in H)) for t in THR}, raw={str(t): int(sum(h['z'] >= t for h in H)) for t in THR},
                    peaks=[dict(x=round(h['x'], 1), y=round(h['y'], 1), vx=round(h['vx'], 2), vy=round(h['vy'], 2), z=round(h['z'], 2), delta=round(h['delta'], 1), seg=h['seg'], known=[k['name'] for k in h.get('known', [])]) for h in H if h['good'] and h['z'] >= 6.5])
    return o


def perm(n, rng):
    while True:
        p = rng.permutation(n)
        if not (p == np.arange(n)).any() and not (np.abs(np.diff(p)) == 1).any(): return p      # no segment in place, no two neighbours left together


def shuffled(d, mode, tag, seed):
    F = stack.Field(d, mode); T = len(F.t); rng = np.random.default_rng(seed); p = perm(stack.NG, rng); src = np.arange(T)
    # blocks of equal numbers of bins (not equal time): every bin is used once, none twice. The last T % 8 bins stay in place.
    n = T // stack.NG
    for i in range(stack.NG): src[i * n:(i + 1) * n] = np.arange(p[i] * n, (p[i] + 1) * n)
    assert len(np.unique(src)) == T
    for n in ('N', 'D'):
        A = np.load(d / f'{n}_{mode}.npy', mmap_mode='r'); B = np.lib.format.open_memmap(d / f'{n}_{mode}{tag}.npy', mode='w+', dtype=A.dtype, shape=A.shape)
        for k in range(len(src)): B[k] = A[src[k]]
        B.flush(); del B
    shutil.copy(d / f'norm_{mode}.npy', d / f'norm_{mode}{tag}.npy')
    return p.tolist()


def main(sec, cam, ccd, ns=6, nf=3):
    name = f's{sec:04}_{cam}_{ccd}'; f = OUT / f'{name}.json'; res = json.load(open(f)) if f.exists() else {}; t0 = time.time()
    def save(): json.dump(res, open(str(f) + '.tmp', 'w'), default=float); Path(str(f) + '.tmp').rename(f)
    d = load.main(sec, cam, ccd); print(f'{time.time()-t0:.0f}s loaded', flush=True)
    for mode, n in (('slow', ns), ('fast', nf)):
        if not (d / f't_{mode}.json').exists(): clean.run(d, mode)
        print(f'{time.time()-t0:.0f}s cleaned {mode}', flush=True)
        if f'{mode} original' not in res:
            stack.run(d, mode); res[f'{mode} original'] = counts(report.summary(d, mode, zmin=6.0)); save()
        print(f'{time.time()-t0:.0f}s {mode} original', {k: v['good'] for k, v in res[f'{mode} original'].items()}, flush=True)
        for s in range(1, n + 1):
            key = f'{mode} shuffle {s}'; tag = f'_sh{s}'
            if key in res: continue
            p = shuffled(d, mode, tag, 100 * s + (mode == 'fast')); stack.run(d, mode, tag=tag); r = counts(report.summary(d, mode, tag=tag, zmin=6.0, known=False)); r['order'] = p; res[key] = r; save()
            for q in d.glob(f'*_{mode}{tag}*'): q.unlink()
            print(f'{time.time()-t0:.0f}s {key} order {p}', {k: v['good'] for k, v in r.items() if k != 'order'}, flush=True)
    print('done', flush=True)


if __name__ == '__main__': main(*map(int, sys.argv[1:]))
