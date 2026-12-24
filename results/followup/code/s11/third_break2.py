"""Does one stretch of time carry the pass? (a) hours when 2019 OO64 (V 22.6) is within 4 px of the track left out; (b) for every orbit, target and controls alike, the strongest of 12 parts left out; (c) the median-like sum with each part capped at z 2.5. After the look."""
import sys; sys.argv = ['third_test.py', 'test', 'may']; sys.path.insert(0, 'results/followup/code/s11')
import json, numpy as np, third_test as T
from pathlib import Path
from search import stack, known, clean
from search.clib import direct
X, O = T.bundle(); F, Q, I, drop = {}, {}, {}, {}
for s, (c, k) in T.SEC.items():
    d = Path(f'data/s{s:04}_{c}_{k}'); F[s] = stack.Field(d, 'fast'); Q[s] = T.paths(O, s, F[s].meta, F[s].t)(F[s].t); I[s] = json.load(open(d / 'third_inj.json')); t = F[s].t; drop[s] = np.zeros(len(t), bool)
    for o in known.load_known(s, c, k):
        if '2019 OO64' in o['name']:
            tr = np.array(o['track'], float); dd = np.hypot(np.interp(t, tr[:, 0], tr[:, 1], left=np.nan, right=np.nan) - Q[s][0][:, 0], np.interp(t, tr[:, 0], tr[:, 2], left=np.nan, right=np.nan) - Q[s][0][:, 1]); drop[s] = np.nan_to_num(dd, nan=99) < 6; print(s, o['name'], 'bins left out', drop[s].sum(), 'part of sector', np.where(drop[s])[0] * 6 // len(t))
key = np.rint(np.concatenate([Q[s][:, [0, len(F[s].t) // 2, -1]].reshape(T.NS, 6) for s in T.SEC], 1) / .6).astype(int); f = np.unique(key, axis=0, return_index=True)[1]
def parts(s, o):
    n = len(F[s].t); g = (np.arange(n) * 6 // n).astype('i4'); g[drop[s]] = 6; a, b = direct(F[s].N, F[s].D, Q[s][f][..., 0] + o[0], Q[s][f][..., 1] + o[1], g, 7, clean.UN, clean.UD); return a, b
def stats(oo):
    p = {s: parts(s, o) for s, o in zip(T.SEC, oo)}; a = np.concatenate([p[s][0] for s in T.SEC], 1); b = np.concatenate([p[s][1] for s in T.SEC], 1); use = np.array([0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12]); A, B = a[:, use], np.maximum(b[:, use], 1e-3); sd = .86; z = A / np.sqrt(B) / sd; k = z.argmax(1); r = np.arange(len(A))
    full = A.sum(1) / np.sqrt(B.sum(1)) / sd; less = (A.sum(1) - A[r, k]) / np.sqrt(B.sum(1) - B[r, k]) / sd; cap = (np.minimum(z, 2.5) * np.sqrt(B)).sum(1) / np.sqrt(B.sum(1)); return np.array([full.max(), less.max(), cap.max()])
rng = np.random.default_rng(78); cs = {s: T.offsets(Q[s], 1000, rng, 45, [np.array(o) for o in I[s]['off']]) for s in T.SEC}; tar = stats([(0, 0)] * 2); C = np.array([stats([cs[s][i] for s in T.SEC]) for i in range(1000)])
for q, n in enumerate(('crossing left out', 'and strongest part left out', 'and parts capped at 2.5')): print(n, 'target', tar[q].round(2), 'controls 50, 95, 99, max', np.percentile(C[:, q], [50, 95, 99, 100]).round(2), 'p', (1 + (C[:, q] >= tar[q]).sum()) / 1001)
