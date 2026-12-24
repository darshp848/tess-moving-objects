"""The grid map around 2003 UP292 in the whole-CCD version of S19 1-4. python refloor/up292c.py DIR"""
import sys, numpy as np
sys.path[:0] = ['.']
import refloor
from search import stack, geom
from search.clib import L
L.omp_set_num_threads(4); F = stack.Field(sys.argv[1], 'slow'); T = F.tile(0, 768); par, ng = geom.tracks(T, F.cfg); _, _, _, b = stack.noise(F, T, par, 1, 0, 768, 0., 1600, 5); dm = float(.25 * np.percentile(b.sum(1), 90)); m, sd, _, _ = stack.noise(F, T, par, 1, 0, 768, dm); wt = np.ascontiguousarray(1 / sd(np.hypot(par[:, 3], par[:, 4])), 'f4'); print('mean', round(m, 2), 'unit', round(float(sd(4.84)), 3), 'least weight', round(dm))
stack.FLOORS['slow'] = 4.; Z, idx, bd = stack.stack(F, 0, 768, par, T, 1, dm, wt); y, x = 843 - 768, 70; print(np.round(Z[y - 6:y + 7, x - 6:x + 7], 1)); q = Z[y - 5:y + 6, x - 5:x + 6]
for k in np.argsort(-q.ravel())[:6]: j, i = np.unravel_index(k, q.shape); p = par[idx[y - 5 + j, x - 5 + i]]; r = stack.refine(F, T, p, 1, (x - 5 + i, 843 - 5 + j), F.cfg['dv']); print('grid', round(float(q[j, i]), 2), 'at', x - 5 + i, 843 - 5 + j, 'v', p[3:5].round(2), 'refined', round((r[1] - m) / float(sd(4.84)), 2), 'at', np.round(r[0][:2], 1))
