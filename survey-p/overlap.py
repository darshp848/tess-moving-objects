"""python survey-p/overlap.py S_C_K S_C_K ...   share of each field already searched, counting the fields named before it."""
import sys, json, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from search.known import field, wcs_of, sky2pix, sky2unit
D = [tuple(map(int, k.split('_'))) for k in json.load(open(ROOT / 'survey-p/done_fields.json'))]; Q = [tuple(map(int, k.split('_'))) for k in sys.argv[1:]]
with ThreadPoolExecutor(3) as p: W = dict(zip(D + Q, p.map(lambda j: wcs_of(field(*j)), D + Q)))
g = (np.arange(32) + .5) * 64; gx, gy = [q.ravel() for q in np.meshgrid(g, g)]; C = {j: sky2unit(*w.all_pix2world(1023.5, 1023.5, 0)) for j, w in W.items()}
for i, j in enumerate(Q):
    s = W[j].all_pix2world(gx, gy, 0); m = []
    for S in (D, D + Q[:i]):
        q = np.zeros(len(gx), bool)
        for k in S:
            if C[k] @ C[j] > np.cos(np.deg2rad(18)): x, y = sky2pix(W[k], *s); q |= (x > 0) & (x < 2048) & (y > 0) & (y < 2048)
        m.append(q.mean())
    print('%d_%d_%d' % j, 'before', round(float(m[0]), 2), 'with the list', round(float(m[1]), 2))
