"""Direct test of the asteroid explanation on one field: mask every catalogued asteroid and search again.

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python -u -m review.reversed.maskrun SECTOR CAM CCD [VMAX] [RADIUS]

Needs the cleaned fast cubes of the field (data/sSSSS_C_D/N_fast.npy, D_fast.npy; shuffle.py leaves them).
In every 1 h bin the matched-filter numerator N and its variance D are set to zero within RADIUS px (default 4.5) of
every catalogued object brighter than VMAX (default 21.5) that moves faster than 18.5 px/day, at the middle and both
ends of the bin. Objects inside the search window are left alone. Then the survey's own forward and reversed search and
cuts run on the masked cubes (tag `_mask`). If asteroid light makes the forward excess, the forward count falls
to the reversed one. Result: /home/user/work-r/reversed/shuffle/<field>_mask.json
"""
import sys, json, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import stack, report
import asteroids as A
from shuffle import counts, OUT


def main(sec, cam, ccd, vmax=21.5, rad=4.5):
    name = f's{sec:04}_{cam}_{ccd}'; d = ROOT / 'data' / name; mode = 'fast'; tag = '_mask'; F = stack.Field(d, mode); t = F.t
    O = A.objects(sec, cam, ccd); use = [o['j'] for o in O['obj'] if o['V'] < vmax and o['rate'] > 18.5]; X, Y, ts = O['X'][:, use], O['Y'][:, use], O['t']
    m = int(np.ceil(rad)); dy, dx = np.mgrid[-m:m + 1, -m:m + 1]; k = dx ** 2 + dy ** 2 <= rad * rad; dx, dy = dx[k], dy[k]; frac = []
    Nn = np.load(d / 'N_fast.npy', mmap_mode='r'); Dd = np.load(d / 'D_fast.npy', mmap_mode='r')
    N2 = np.lib.format.open_memmap(d / f'N_fast{tag}.npy', mode='w+', dtype=Nn.dtype, shape=Nn.shape); D2 = np.lib.format.open_memmap(d / f'D_fast{tag}.npy', mode='w+', dtype=Dd.dtype, shape=Dd.shape)
    for i, ti in enumerate(t):
        M = np.zeros((2048, 2048), bool)
        for dt in (-.5 / 24, 0, .5 / 24):
            x = np.array([np.interp(ti + dt, ts, X[:, j]) for j in range(X.shape[1])]); y = np.array([np.interp(ti + dt, ts, Y[:, j]) for j in range(Y.shape[1])])
            g = np.isfinite(x) & np.isfinite(y); xi = (np.rint(x[g]).astype(int)[:, None] + dx).ravel(); yi = (np.rint(y[g]).astype(int)[:, None] + dy).ravel(); q = (xi >= 0) & (xi < 2048) & (yi >= 0) & (yi < 2048); M[yi[q], xi[q]] = True
        a = np.array(Nn[i]); a[M] = 0; N2[i] = a; a = np.array(Dd[i]); a[M] = 0; D2[i] = a; frac.append(M.mean())
    N2.flush(); D2.flush(); del N2, D2
    import shutil; shutil.copy(d / 'norm_fast.npy', d / f'norm_fast{tag}.npy')
    print('objects masked', len(use), 'mean share of pixels masked per bin', float(np.mean(frac)), flush=True)
    stack.run(d, mode, tag=tag); r = counts(report.summary(d, mode, tag=tag, zmin=6.0)); r['masked_objects'] = len(use); r['masked_share'] = float(np.mean(frac)); r['vmax'] = vmax; r['radius'] = rad
    for n in ('fwd', 'rev'):
        sp = np.array([np.hypot(p['vx'], p['vy']) for p in r[n]['peaks']]); r[n]['fast14'] = int((sp >= 14).sum()); r[n]['slow14'] = int((sp < 14).sum())
    json.dump(r, open(OUT / f'{name}_mask.json', 'w'), default=float)
    for q in d.glob(f'*_fast{tag}*'): q.unlink()
    print('masked run', {n: (r[n]['good'], 'at 14 px/day and more:', r[n]['fast14'], 'below:', r[n]['slow14']) for n in ('fwd', 'rev')}, flush=True)


if __name__ == '__main__': a = sys.argv[1:]; main(*map(int, a[:3]), *map(float, a[3:]))
