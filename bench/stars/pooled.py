"""Extra test: ours against tglc+ours on the first and the fresh fakes of a field, alone and together. pooled.py OUT.json NAME first.json fresh.json [NAME first fresh ...]"""
import sys, json, numpy as np
def get(f):
    d = json.load(open(f)); k = [i for i, o in enumerate(d['objects']) if o['kind'] == 'fake']; g = lambda m: np.array(d['methods'][m]['sn'])[k]; return np.c_[g('ours'), g('tglc+ours'), [d['objects'][i]['V'] for i in k]]
def boot(X, f): r = np.random.default_rng(1); return [round(float(v), 3) for v in (f(X), *np.percentile([f(X[r.integers(0, len(X), len(X))]) for _ in range(5000)], [2.5, 97.5]))]
R = {'ratio of medians': lambda X: np.median(X[:, 1]) / np.median(X[:, 0]), 'median single ratio (ours 4 or more)': lambda X: np.median((X[:, 1] / X[:, 0])[X[:, 0] >= 4]), 'median single difference': lambda X: np.median(X[:, 1] - X[:, 0]), 'sum over sum': lambda X: X[:, 1].sum() / X[:, 0].sum()}
out = {}; a = sys.argv[2:]; print('| Field | Fakes | n | ' + ' | '.join(R) + ' |\n|' + '---|' * 7)
for n, p, q in zip(a[::3], a[1::3], a[2::3]):
    A, B = get(p), get(q)
    for s, X in (('first', A), ('fresh', B), ('both', np.r_[A, B])): v = {k: boot(X, f) for k, f in R.items()}; out[f'{n} {s}'] = dict(n=len(X), **v); print(f'| {n} | {s} | {len(X)} | ' + ' | '.join(f'{c[0]:.2f} ({c[1]:.2f} to {c[2]:.2f})' for c in v.values()) + ' |')
json.dump(out, open(sys.argv[1], 'w'), indent=1)
