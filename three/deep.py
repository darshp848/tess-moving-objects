"""First-sector peaks down to z 5.0 (grid floor 4.7), for the test of a lower first line. python -m three.deep [real|inj]"""
import sys, json, time
from pathlib import Path
from search import stack, report


import inspect
exec(inspect.getsource(stack.one_tile).replace('z < 5.5', 'z < 4.95'), stack.__dict__)      # the survey code drops refined peaks under 5.5


def init(d, mode, tag): stack.FLOOR = 4.7; stack.L.omp_set_num_threads(1); stack.W['F'] = stack.Field(d, mode, tag)


if __name__ == '__main__':
    t0 = time.time(); d = Path('data/s0019_1_4'); tag = '_inj' if sys.argv[1] == 'inj' else ''; out = Path('data/deep'); out.mkdir(exist_ok=True); stack.FLOOR = 4.7; stack.init = init; sg = (1,)
    P = stack.run(d, 'slow', sg, tag=tag, top=1200, out=out, procs=2); F = stack.Field(d, 'slow', tag); R = {}
    for s in sg:
        H = report.localise(F, report.dedupe(F, P[s], s, 5.0), s); R['fwd' if s > 0 else 'rev'] = H; print(tag, s, 'grid peaks', sum(v['npeak'] for v in P[s].values()), 'good', {z: sum(h['good'] and h['z'] >= z for h in H) for z in (5, 5.25, 5.5, 5.75, 6, 6.5)}, round(time.time() - t0), 's', flush=True)
    json.dump(R, open(out / f'summary{tag}.json', 'w'), default=float)
