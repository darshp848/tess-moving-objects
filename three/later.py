"""Blind peaks of a later sector in the real images, survey settings: python -m three.later SEC"""
import sys, json
from search import stack, report
from three.plant import FIELDS, name
if __name__ == '__main__':
    f = [f for f in FIELDS if f[0] == int(sys.argv[1])][0]; stack.run(name(f), 'slow', (1,), procs=2); H = report.summary(name(f), 'slow', '', zmin=6.0, known=False)['fwd']; json.dump(H, open(f'data/realfull_s{f[0]:04d}.json', 'w'), default=float); print(len(H), 'good', sum(h['good'] for h in H))
