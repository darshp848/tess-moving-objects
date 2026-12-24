"""First sector: clean and search (forward and reversed), grid floor 5.4 so that refined peaks of 6.0 and more are complete.
python -m three.s19 [real|inj]"""
import sys, json
from pathlib import Path
from search import clean, stack, report
stack.FLOOR = 5.4


def init(d, mode, tag): stack.FLOOR = 5.4; stack.L.omp_set_num_threads(1); stack.W['F'] = stack.Field(d, mode, tag)


if __name__ == '__main__':
    d = Path(sys.argv[2] if len(sys.argv) > 2 else 'data/s0019_1_4'); inj = sys.argv[1] == 'inj'; tag = '_inj' if inj else ''; sg = (1,) if inj else (1, -1)
    if not (d / f'norm_slow{tag}.npy').exists() or not (d / 't_slow.json').exists(): clean.run(d, 'slow', 'cube_inj.npy' if inj else 'cube.npy', 4, tag)
    stack.init = init; stack.run(d, 'slow', sg, tag=tag)
    R = report.summary(d, 'slow', tag, zmin=5.8); json.dump(R, open(d / f'summary{tag}.json', 'w'), default=float)
    for n, H in R.items(): print(n, 'all >=6', sum(h['z'] >= 6 for h in H), 'pass cuts', {t: sum(h['good'] and h['z'] >= t for h in H) for t in (6, 6.25, 6.5, 7, 7.5)})
