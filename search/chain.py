"""Fields one after the other, the next one loading while the present one is computed.   TESS_FAST=1 python -m search.chain QUEUE.txt PART [slow]

QUEUE.txt: one field per line, "SECTOR CAM CCD". It is read again after every field, so lines may be added, moved or taken out at any time, except the
one that is loading already (it is named in the output). Fields with a record in results/part-PART are passed over. Claims stay your own work:
claim a field before you put it in the queue. A field that fails twice is left out and named at the end. Ends when the queue is empty.
"""
import subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


def queue(f): return [tuple(map(int, l.split()[:3])) for l in open(f) if len(l.split()) >= 3 and l.lstrip()[0] != '#']


def main(f, part, modes):
    bad = {}; last = 'fast' if modes == ['fast'] else 'slow'
    done = lambda q: (ROOT / 'results' / f'part-{part}' / (f's{q[0]:04}_{q[1]}_{q[2]}' + ('_slow' if last == 'slow' else '') + '.json')).exists()
    while todo := [q for q in dict.fromkeys(queue(f)) if not done(q) and bad.get(q, 0) < 2]:
        q = todo[0]; n = todo[1] if len(todo) > 1 else None; t = time.time(); print('CHAIN field', *q, 'loading next', n, flush=True)
        r = subprocess.run([sys.executable, '-m', 'search.field', *map(str, q), part, *modes, *([f'next={n[0]},{n[1]},{n[2]}'] if n else [])], cwd=ROOT).returncode
        print('CHAIN', *q, 'ended' if done(q) else f'FAILED (code {r})', f'{(time.time()-t)/60:.1f} min', flush=True)
        if not done(q): bad[q] = bad.get(q, 0) + 1
    if bad: print('CHAIN failures:', {' '.join(map(str, k)): v for k, v in bad.items()})


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], [m for m in ('fast', 'slow') if m in sys.argv[3:]])
