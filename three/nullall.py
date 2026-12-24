"""Shifted sets of all three starts together: false passes per pilot and upper 95% limit. python -m three.nullall FILES..."""
import json, sys, numpy as np
from scipy.stats import chi2
from three.rules import passes
A = []
for fs in (['null_0.json'], ['null_s59_0.json', 'null_s59_250.json'], ['null_s73_0.json', 'null_s73_250.json']):
    D = []
    for f in fs:
        try: D += json.load(open('results/three/' + f))
        except FileNotFoundError: pass
    if not D or 's73' in fs[0]: continue      # stopped: only 10 of 180 jobs
    npk = len({(d['x'], d['y']) for d in D}); ns = len(D) * 50 / npk; b = {}
    for d in D:
        for v in d['res']:
            if passes(v, 0): k = d['x'], d['y'], v['set']; b[k] = max(b.get(k, 0), v['zj'])
    A.append((fs[0], npk, ns, np.array(list(b.values())))); print(fs[0], 'peaks', npk, 'sets', ns)
r = np.random.default_rng(0)
for l in np.arange(9.4, 11.6, .1):
    n = [int((z >= l).sum()) for *_, z in A]; m = sum(k / a[2] for k, a in zip(n, A)); up = np.percentile(sum(r.gamma(k + 1, 1 / a[2], 20000) for k, a in zip(n, A)), 95); print(f'{l:.1f} false passes {n} per pilot {m:.3f} upper 95% {up:.3f}')
