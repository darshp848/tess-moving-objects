"""Why was (28978) Ixion (V 19.4) not found in S39 1-3? Forced sum along the JPL-based track of known.py, by parts of the sector, and a small shift map."""
import json, numpy as np
from pathlib import Path
from search import stack, known, clean
from search.clib import direct
F = stack.Field(Path('data/s0039_1_3'), 'slow'); K = known.load_known(39, 1, 3); t = F.t
for nm in ('Ixion', '2010 KZ39', '2006 VA', '2021 LN8'):
    for o in K:
        if nm not in o['name']: continue
        tr = np.array(o['track'], float); q = np.c_[np.interp(t, tr[:, 0], tr[:, 1]), np.interp(t, tr[:, 0], tr[:, 2])]; G = np.stack(np.meshgrid(np.arange(-5, 5.1, .5), np.arange(-5, 5.1, .5)), -1).reshape(-1, 1, 2)
        a, b = direct(F.N, F.D, *(q[None] + G).transpose(2, 0, 1).copy(), np.zeros(len(t), 'i4'), 1, clean.UN, clean.UD); z = a[:, 0] / np.sqrt(np.maximum(b[:, 0], 1e-3)); k = z.argmax(); g = (np.arange(len(t)) * 8 // len(t)).astype('i4'); a8, b8 = direct(F.N, F.D, *(q[None] + G[k]).transpose(2, 0, 1).copy(), g, 8, clean.UN, clean.UD)
        i, j = np.rint(q).astype(int).T; ok = (i >= 0) & (j >= 0) & (i < 2048) & (j < 2048); D = np.array([F.D[n, y, x] if u else 0 for n, (x, y, u) in enumerate(zip(i, j, ok))], float)
        print(o['name'], 'V', o['V'], 'rate', round(o['rate_px_day'], 2), 'x', q[[0, -1], 0].round(1), 'y', q[[0, -1], 1].round(1), '| on track z', z[(np.abs(G[:, 0]) < .01).all(1)].round(1), 'best', z[k].round(1), 'at', G[k, 0], 'parts z', (a8[0] / np.sqrt(np.maximum(b8[0], 1e-3))).round(1), 'share of bins without weight', round(float((D <= 0).mean()), 2), 'median weight', np.median(D), 'of field', np.median(np.abs(np.array(F.D[len(t) // 2], float))))
