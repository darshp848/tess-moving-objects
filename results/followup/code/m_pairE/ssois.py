"""Exposure list from CADC SSOIS along the best orbit with e < 1, in blocks of 200 days with osculating elements from my own n-body states."""
import sys, json, re, numpy as np, time; sys.path[:0] = ['/home/user/pairE_data/code']; import orb, arch
from concurrent.futures import ThreadPoolExecutor
Z = np.load('/home/user/pairE_data/cloud3.npz'); el = orb.elements(Z['X'], Z['V']); ok = el['e'] < .995; k = np.where(ok)[0][np.argmin(Z['chi2'][ok])]; print('orbit used', {a: round(float(v[k]), 3) for a, v in el.items()}, 'chi2', Z['chi2'][k])
X, V = Z['X'][k:k+1], Z['V'][k:k+1]; B = np.arange(56200., 61400., 200.); mid = B + 100; P, W = orb.states(X, V, mid + 2400000.5); rows = []
def one(j):
    s0 = orb.bodies(mid[j] + 2400000.5)[0]; sv = orb.bodies(mid[j] + 2400001.)[0] - orb.bodies(mid[j] + 2400000.)[0]
    try: e = arch.state_to_elements(P[0, j] - s0, W[0, j] - sv, mid[j]); return arch.exposures(e, B[j], B[j] + 200)
    except Exception as x: return f'{B[j]} {type(x).__name__} {x}'
with ThreadPoolExecutor(3) as ex:
    for j, r in enumerate(ex.map(one, range(len(B)))):
        print(B[j], r if isinstance(r, str) else len(r), flush=True); rows += [] if isinstance(r, str) else r
json.dump(rows, open('/home/user/pairE_data/lists/ssois3.json', 'w'), indent=0); import collections; print(collections.Counter(r['archive'] for r in rows))
