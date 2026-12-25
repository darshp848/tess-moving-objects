"""Test of one field (rule: FIELD-RULE.md). Run after the normal field run with `keep`, which leaves the cubes in place.

python survey-p/testfield.py SECTOR CAM CCD OUT.json

Planted objects: 400 for each range (search/inject.py, seed 21, same settings as the gate fields), put into the binned images
before star subtraction, cleaned and searched blind by the survey's own code, judged by search/evaluate.py.
Shuffled tracks: the cleaned cube in 8 blocks of equal bins, new order (design of review/reversed/shuffle.py, branch fable-review).
Every step is saved, so a run that dies goes on with the same command. Nothing in search/ is changed.
"""
import os
for v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")      # before numpy, as search/__init__.py does
import sys, json, time, shutil, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from search import clean, stack, report, inject, evaluate
THR = (6.5, 7.0, 7.5)


def counts(R): return {n: {str(t): int(sum(h['good'] and h['z'] >= t for h in H)) for t in THR} for n, H in R.items()}


def drop(d, mode, tag):
    for q in list(d.glob(f'?_{mode}{tag}.npy')) + list(d.glob(f'norm_{mode}{tag}.npy')): q.unlink()


def perm(n, r):
    while True:
        p = r.permutation(n)
        if not (p == np.arange(n)).any() and not (np.abs(np.diff(p)) == 1).any(): return p


def shuffled(d, mode, tag, seed):
    T = np.load(d / f'N_{mode}.npy', mmap_mode='r').shape[0]; p = perm(8, np.random.default_rng(seed)); n = T // 8; src = np.arange(T)
    for i in range(8): src[i * n:(i + 1) * n] = np.arange(p[i] * n, (p[i] + 1) * n)
    for q in 'ND':
        A = np.load(d / f'{q}_{mode}.npy', mmap_mode='r'); B = np.lib.format.open_memmap(d / f'{q}_{mode}{tag}.npy', mode='w+', dtype=A.dtype, shape=A.shape)
        for k in range(T): B[k] = A[src[k]]
        B.flush(); del B
    shutil.copy(d / f'norm_{mode}.npy', d / f'norm_{mode}{tag}.npy'); return p.tolist()


def main(s, c, k, out):
    d = ROOT / 'data' / f's{s:04}_{c}_{k}'; out = Path(out); res = json.load(open(out)) if out.exists() else dict(sector=s, cam=c, ccd=k); t0 = time.time()
    def save(): json.dump(res, open(out, 'w'), indent=0, default=float)
    for mode, seeds in (('slow', (1, 2)), ('fast', (1,))):
        if f'planted {mode}' not in res:
            inject.run(d, mode, 400, seed=21, mags=(20.5, 23.), src='cube.npy', dst='cube_inj.npy'); clean.run(d, mode, src='cube_inj.npy', tag='_inj'); stack.run(d, mode, signs=(1,), tag='_inj')
            res[f'planted {mode}'] = evaluate.run(d, mode); save(); drop(d, mode, '_inj'); (d / 'cube_inj.npy').unlink(missing_ok=True)
            print(f'{time.time()-t0:.0f}s planted {mode}', flush=True)
        for q in seeds:
            key = f'shuffled {mode} {q}'
            if key in res: continue
            p = shuffled(d, mode, f'_sh{q}', 100 * q + (mode == 'fast')); stack.run(d, mode, tag=f'_sh{q}'); res[key] = dict(counts(report.summary(d, mode, tag=f'_sh{q}', zmin=6., known=False)), order=p); save(); drop(d, mode, f'_sh{q}')
            print(f'{time.time()-t0:.0f}s {key}', res[key], flush=True)


if __name__ == '__main__': main(*map(int, sys.argv[1:4]), sys.argv[4])
