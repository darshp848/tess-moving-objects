"""tools/scene.py of branch tools-1 (this project's own scene model, not an outside program): Gaia scene with MAST PRF, fitted as linear images, functions unchanged.
Outputs: 'scene' = its fit alone (kind g2), and scene + our cleaning (its intended use; our slow mode).  run_scene.py OURS_ROOT SCENE_DIR FIELD_DIR FULL_CUBE_DIR GAIA_CSV RUN_DIR
"""
import os, sys, json, numpy as np
from pathlib import Path
ours, sd, fd, full, csv, rd = sys.argv[1:7]; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.chdir(ours); sys.path[:0] = [str(Path(__file__).parent), ours, sd]
import data, scene, pandas as pd
F = data.Field(fd); full = Path(full); rd = Path(rd); B = data.BLK; blocks = np.array(open(rd / 'blocks.txt').read().split(), int).reshape(-1, 2); tmp = rd / 'scene_tmp'; tmp.mkdir(exist_ok=True)
for q in ('meta.json', 'ref.npy'):
    if not (tmp / q).exists(): (tmp / q).symlink_to(full / q)
q = pd.read_csv(csv); q = q[np.isfinite(q.phot_g_mean_mag)].copy(); q['bp_rp'] = q.phot_bp_mean_mag - q.phot_rp_mean_mag; q[['ra', 'dec', 'pmra', 'pmdec', 'phot_g_mean_mag', 'bp_rp']].to_csv(tmp / 'g.csv', index=False); meta = json.load(open(tmp / 'meta.json')); st = scene.stars(meta, [tmp / 'g.csv']); X0 = blocks[:, 1].min()
cube = np.load(full / 'cube.npy', mmap_mode='r'); idx = [b['bin'] for b in meta['bins']]
for y0 in np.unique(blocks[:, 0]):
    if all((rd / f'scene_{c}' / f'r_{y0:04}_{x:04}.npy').exists() for c in ('fakes', 'nofakes') for x in np.unique(blocks[:, 1])): continue
    ya, yb = y0 - 4, y0 + B + 4; G = scene.render(meta, st, ya, yb); log = []
    # position offset as in scene_strip, but only from the blocks of this region (stars are loaded only there)
    ref = np.load(tmp / 'ref.npy'); M = (ref - scene.load.expand(scene.load.smooth_bg(ref)))[ya:yb]; M = (M + np.median(np.asarray(cube[idx[::3], ya:yb], 'f4'), 0)).astype('f4'); dx = dy = 0.
    for it in range(3):
        G = scene.render(meta, st, ya, yb, dx, dy); r = []
        for c in np.unique(blocks[:, 1]):
            m = M[:, c:c + B]; u = m < scene.SAT; D = np.stack([*G[:, :, c:c + B], *scene.plane(*m.shape)], -1)[u]; w = 1 / np.sqrt(np.maximum(m[u], 0) + 100 + (.02 * m[u])**2); p = np.linalg.lstsq(D * w[:, None], m[u] * w, rcond=None)[0]; r.append((p[0], -p[1] / p[0], -p[2] / p[0], 1 - np.var((m[u] - D @ p) * w) / np.var(m[u] * w)))
        r = np.median(r, 0); log.append(np.round(r, 3).tolist())
        if it < 2: dx -= r[1]; dy -= r[2]
    print('scene', y0, 'scale dx dy explained', log, flush=True)
    for x0 in np.unique(blocks[:, 1]):
        T = scene.templates('g2', G[:, :, x0:x0 + B], M[:, x0:x0 + B])
        for c in ('fakes', 'nofakes'):
            X = F.bin3(F.flux(f'cube_{c}.npy', ya, x0, B + 8, B, ref=False)); R = scene.fit_off(X.reshape(len(X), -1), T, M[:, x0:x0 + B], nframe=6.).reshape(X.shape)[:, 4:-4]; o = rd / f'scene_{c}'; o.mkdir(exist_ok=True); np.save(o / f'r_{y0:04}_{x0:04}.npy', R.astype('f4'))
