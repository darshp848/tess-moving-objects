"""Blind recovery of planted objects, for one version of the code.
python -m speed.planted make DIR          400 fast + 400 slow objects into one cube (cube_inj.npy), V 20.5 to 22.7
python -m speed.planted run DIR OUT.json  clean, search forward, cuts, duplicates: z of every object from the final list
Run it from the root of the version that is tested (the unchanged one: a checkout of origin/lead with this file copied in)."""
import search          # first: it sets one BLAS thread per process
import json, os, sys, time, numpy as np
from pathlib import Path
from search import clean, inject, report, stack
MODES = ('fast', 'slow')
if __name__ == '__main__':
    d = Path(sys.argv[2])
    if sys.argv[1] == 'make':
        inject.run(d, 'fast', 400, seed=101, mags=(20.5, 22.7), dst='cube_a.npy'); inject.run(d, 'slow', 400, seed=102, mags=(20.5, 22.7), src='cube_a.npy'); os.unlink(d / 'cube_a.npy')
    else:
        out = {}
        for m in MODES:
            a = time.time(); clean.run(d, m, src='cube_inj.npy', tag='_inj'); b = time.time(); P = stack.run(d, m, signs=(1,), tag='_inj')[1]; c = time.time(); F = stack.Field(d, m, '_inj')
            H = [h for h in report.localise(F, report.dedupe(F, P, 1, 6.0), 1) if h['good']]; I = json.load(open(d / f'inj_{m}.json')); z = inject.match(I, {'all': dict(hits=H)}, m, 0.)
            out[m] = dict(clean=b - a, search=c - b, z=z.tolist(), V=[o['V'] for o in I], rate=[o['rate'] for o in I], over75=int(sum(h['z'] >= 7.5 for h in H))); print(m, 'found', int((z >= 7.5).sum()), 'of', len(z), f'clean {b-a:.0f} search {c-b:.0f} s', flush=True)
            for q in 'ND': os.unlink(d / f'{q}_{m}_inj.npy')
            for q in d.glob(f'peaks_{m}_inj*'): q.unlink()
        json.dump(out, open(sys.argv[3], 'w'))
