import sys, json, numpy as np
sys.path[:0] = ['.']
import refloor
from search import stack, report, cuts
F = stack.Field(sys.argv[1], 'slow'); P = json.load(open(sys.argv[1] + '/peaks_slow_fwd.json')); H = report.dedupe(F, P, 1, 6.0); n = lambda H: [(round(h['z'], 2), round(h['x'], 1), round(h['y'], 1), h['good'], h.get('rough'), h.get('z0loc')) for h in H if np.hypot(h['x'] - 70, h['y'] - 843) < 40]
print('after removal of duplicates', n(H)); print('after local scaling', n(report.localise(F, H, 1)))
