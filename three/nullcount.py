"""False passes of the shifted sets: python -m three.nullcount null_0.json [NSETS]"""
import sys, json, numpy as np
from collections import Counter
from scipy.stats import chi2
from three.rules import passes
D = json.load(open('results/three/' + sys.argv[1])); done = Counter(); H = {}
for d in D: H.setdefault((d['x'], d['y'], d['z']), []).append(d)
seg = 'noseg' not in sys.argv; N = int(sys.argv[2]); B = 50; npk = 34; ns = len(D) * B / npk; best = {}
for d in D:
    for v in d['res']:
        if passes(v, 0, seg=seg): k = (d['x'], d['y'], v['set']); best[k] = max(best.get(k, 0), v['zj'])
z = np.array(list(best.values())); print('sets', round(ns, 1), 'segments test', seg)
for t in np.arange(8.0, 10.6, .1): n = int((z >= t).sum()); print(f'{t:.1f}  {n:5d}  per pilot {n/ns:.4f}  upper 95% {chi2.ppf(.95, 2*n+2)/2/ns:.4f}')
c = Counter((round(k[0]), round(k[1])) for k, v in best.items() if v >= 9.); print('peaks with most at 9:', c.most_common(8))
