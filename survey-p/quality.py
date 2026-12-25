"""How much of a sector is spoilt by scattered light, from a few frames.  python survey-p/quality.py S C K [S C K ...]
28 frames spread evenly over the sector; background = median of the calibrated frame. A frame is clean if its background is within 40 e/s of the
10th percentile of the frames. Prints the share of clean frames. No object can be seen in this."""
import os
for v in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(v, '1')
import sys, json; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np
from search.load import frames, grab
f = ROOT / 'survey-p/quality.json'; a = list(map(int, sys.argv[1:]))
def one(k):
    i, A, _ = grab(k); return (np.nan, np.nan) if A is None else (float(np.median(A[::8, ::8])), float(np.percentile(A[::8, ::8], 5)))
for j in zip(a[::3], a[1::3], a[2::3]):
    try: K = frames(*j)
    except Exception as e: print(j, e); continue
    if len(K) < 200: print(j, 'only', len(K), 'frames'); continue
    with ThreadPoolExecutor(3) as p: B = np.array(list(p.map(one, [K[int(i)] for i in np.linspace(3, len(K) - 4, 28)])))
    b = B[:, 1]; lo = np.nanpercentile(b, 10); clean = float((b < lo + 40).mean()); r = dict(frames=len(K), clean=round(clean, 2), low=round(float(lo)), dropped=int(np.isnan(b).sum()), rel=[None if np.isnan(x) else round(float(x - lo)) for x in b])
    print('S%d %d-%d' % j, r, flush=True); d = json.load(open(f)) if f.exists() else {}; d['%d_%d_%d' % j] = r; json.dump(d, open(f, 'w'), indent=0)
