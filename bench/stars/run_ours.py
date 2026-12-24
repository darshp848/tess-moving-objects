"""Our cleaning, unchanged: search/clean.py `block`, called as `work` does (slow mode, 128 px blocks, 3 h bins). Saves the residual before weights.

Usage: run_ours.py OURS_ROOT FIELD_DIR OUT CUBE_OR_RESIDUAL_DIR y0 x0 [...]   (a directory as input = clean residuals of another method: extra test)
"""
import os, sys, time
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(k, '1')
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, sys.argv[1])
import data
from search import clean
if __name__ == '__main__':
    a = sys.argv[2:]; F = data.Field(a[0]); out = Path(a[1]); out.mkdir(parents=True, exist_ok=True); cfg = clean.CFG['slow']; assert cfg['hours'] == 3
    tn = np.array([b['noise'] for b in F.meta['bins']]); bins = clean.groups(F.meta, 3); assert all((p == q).all() for p, q in zip(bins, F.g3))
    nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins])
    for y0, x0 in np.array(a[3:], int).reshape(-1, 2):
        f = out / f'r_{y0:04}_{x0:04}.npy'
        if Path(a[2]).is_dir(): X = np.nan_to_num(np.load(Path(a[2]) / f.name))
        else:
            C = F.flux(a[2], y0, x0, data.BLK, data.BLK, ref=False); X = np.stack([C[g].mean(0) if len(g) > 1 else C[g[0]] for g in bins])
        t0 = time.time(); r, sg, s = clean.block(X.reshape(len(X), -1), F.t3, cfg, nz); np.save(f, r.reshape(X.shape).astype('f4')); print(f'ours {a[2]} block {y0} {x0} {time.time()-t0:.1f}s bins dropped {int((s > 100).sum())}', flush=True)
