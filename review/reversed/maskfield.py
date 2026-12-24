"""Mask test on one field, rule in mask_rule.txt:  before, after masking catalogued asteroids, and block shuffles.

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache taskset -c 0-2 python -u -m review.reversed.maskfield SECTOR CAM CCD [NSHUFFLE]

Fast range only. Uses at most 3 processes. Every step is kept, so the command can be given again after a stop.
Result: /home/user/work-r/reversed/mask/<field>.json  (copied to review/reversed/maskfield_<field>.json by hand).
"""
import sys, json, time, shutil, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import load, clean, stack, report
import asteroids as A
from shuffle import shuffled
OUT = Path('/home/user/work-r/reversed/mask'); OUT.mkdir(exist_ok=True); P = 3; MODE = 'fast'
RADII = ((11, 30.), (13, 20.), (15, 12.), (17, 8.), (19, 6.), (21.5, 4.5))      # V below: radius in px


def table(R):
    """Counts of peaks passing the cuts; forward ones named by search/known.py are left out."""
    o = {}
    for n, H in R.items():
        g = [h for h in H if h['good'] and h['z'] >= 6.5 and not (n == 'fwd' and h.get('known'))]; sp = np.array([np.hypot(h['vx'], h['vy']) for h in g]); z = np.array([h['z'] for h in g])
        o[n] = {f'{t}': dict(all=int((z >= t).sum()), below14=int(((z >= t) & (sp < 14)).sum()), from14=int(((z >= t) & (sp >= 14)).sum())) for t in (6.5, 7.5)}
        o[n]['known'] = [dict(name=h['known'][0]['name'], x=round(h['x'], 1), y=round(h['y'], 1), z=round(float(h['z']), 2), z0loc=round(float(h.get('z0loc', h['z'])), 2)) for h in H if n == 'fwd' and h.get('known') and h['z'] >= 6.5]
        o[n]['peaks'] = [dict(x=round(h['x'], 1), y=round(h['y'], 1), vx=round(h['vx'], 2), vy=round(h['vy'], 2), z=round(float(h['z']), 2), z0loc=round(float(h.get('z0loc', h['z'])), 2), good=bool(h['good']), known=[k['name'] for k in h.get('known', [])]) for h in H if h['z'] >= 6.5 and (h['good'] or h['z'] >= 9)]
    return o


def mask(d, sec, cam, ccd, tag='_mask', vmin=-99.):
    F = stack.Field(d, MODE); t = F.t; O = A.objects(sec, cam, ccd); ob = [o for o in O['obj'] if vmin <= o['V'] < RADII[-1][0] and o['rate'] > 18.5]
    X, Y, ts = O['X'], O['Y'], O['t']; grp = []; lo = -99
    for v, rad in RADII:
        j = np.array([o['j'] for o in ob if lo <= o['V'] < v], int); lo = v; m = int(np.ceil(rad)); dy, dx = np.mgrid[-m:m + 1, -m:m + 1]; k = dx ** 2 + dy ** 2 <= rad * rad; grp.append((j, dx[k], dy[k]))
    Nn = np.load(d / 'N_fast.npy', mmap_mode='r'); Dd = np.load(d / 'D_fast.npy', mmap_mode='r'); frac = []
    N2 = np.lib.format.open_memmap(d / f'N_fast{tag}.npy', mode='w+', dtype=Nn.dtype, shape=Nn.shape); D2 = np.lib.format.open_memmap(d / f'D_fast{tag}.npy', mode='w+', dtype=Dd.dtype, shape=Dd.shape)
    for i, ti in enumerate(t):
        M = np.zeros((2048, 2048), bool)
        for dt in (-.5 / 24, 0, .5 / 24):
            a = np.clip(np.searchsorted(ts, ti + dt) - 1, 0, len(ts) - 2); f = (ti + dt - ts[a]) / (ts[a + 1] - ts[a])
            for j, dx, dy in grp:
                if not len(j): continue
                x = X[a, j] * (1 - f) + X[a + 1, j] * f; y = Y[a, j] * (1 - f) + Y[a + 1, j] * f; g = np.isfinite(x) & np.isfinite(y)
                xi = (np.rint(x[g]).astype(int)[:, None] + dx).ravel(); yi = (np.rint(y[g]).astype(int)[:, None] + dy).ravel(); q = (xi >= 0) & (xi < 2048) & (yi >= 0) & (yi < 2048); M[yi[q], xi[q]] = True
        b = np.array(Nn[i]); b[M] = 0; N2[i] = b; b = np.array(Dd[i]); b[M] = 0; D2[i] = b; frac.append(float(M.mean()))
    N2.flush(); D2.flush(); del N2, D2; shutil.copy(d / 'norm_fast.npy', d / f'norm_fast{tag}.npy')
    return dict(objects=len(ob), by_radius={str(r): int(len(g[0])) for (v, r), g in zip(RADII, grp)}, share_of_pixels=float(np.mean(frac)))


def main(sec, cam, ccd, nsh=2):
    name = f's{sec:04}_{cam}_{ccd}'; f = OUT / f'{name}.json'; res = json.load(open(f)) if f.exists() else {}; t0 = time.time()
    def save(): json.dump(res, open(str(f) + '.tmp', 'w'), default=float); Path(str(f) + '.tmp').rename(f)
    d = load.main(sec, cam, ccd); print(f'{time.time()-t0:.0f}s loaded', flush=True)
    if not (d / f't_{MODE}.json').exists(): clean.run(d, MODE, procs=P)
    print(f'{time.time()-t0:.0f}s cleaned', flush=True)
    if 'before' not in res:
        stack.run(d, MODE, procs=P); res['before'] = table(report.summary(d, MODE, zmin=6.0)); save()
    print(f'{time.time()-t0:.0f}s BEFORE', {n: {k: v for k, v in res['before'][n].items() if k in ('6.5', '7.5')} for n in ('fwd', 'rev')}, flush=True)
    if 'after' not in res:
        m = mask(d, sec, cam, ccd); print(f'{time.time()-t0:.0f}s masked', m, flush=True)
        stack.run(d, MODE, tag='_mask', procs=P); r = table(report.summary(d, MODE, tag='_mask', zmin=6.0)); r['mask'] = m; res['after'] = r; save()
        for q in d.glob('*_fast_mask*'): q.unlink()
    print(f'{time.time()-t0:.0f}s AFTER', {n: {k: v for k, v in res['after'][n].items() if k in ('6.5', '7.5')} for n in ('fwd', 'rev')}, res['after']['mask'], flush=True)
    # added after the first result (post hoc, not in mask_rule.txt): mask only the asteroids of V 15 to 21.5 and leave the bright
    # ones as search/clean.py has them, because the large holes around bright asteroids switch off the local-S/N scaling there
    if 'after_faint_only' not in res and 'faint' in sys.argv:
        m = mask(d, sec, cam, ccd, tag='_mfaint', vmin=15.); print(f'{time.time()-t0:.0f}s masked faint only', m, flush=True)
        stack.run(d, MODE, tag='_mfaint', procs=P); r = table(report.summary(d, MODE, tag='_mfaint', zmin=6.0)); r['mask'] = m; res['after_faint_only'] = r; save()
        for q in d.glob('*_fast_mfaint*'): q.unlink()
        print(f'{time.time()-t0:.0f}s AFTER faint only', {n: {k: v for k, v in r[n].items() if k in ('6.5', '7.5')} for n in ('fwd', 'rev')}, flush=True)
    for s in range(1, nsh + 1):
        key = f'shuffle {s}'; tag = f'_sh{s}'
        if key in res: continue
        p = shuffled(d, MODE, tag, 100 * s + 1); stack.run(d, MODE, tag=tag, procs=P); r = table(report.summary(d, MODE, tag=tag, zmin=6.0)); r['order'] = p; res[key] = r; save()
        for q in d.glob(f'*_fast{tag}*'): q.unlink()
        print(f'{time.time()-t0:.0f}s {key} order {p}', {n: {k: v for k, v in r[n].items() if k in ('6.5', '7.5')} for n in ('fwd', 'rev')}, flush=True)
    print('done', flush=True)


if __name__ == '__main__': main(*[int(a) for a in sys.argv[1:] if a.isdigit()])
