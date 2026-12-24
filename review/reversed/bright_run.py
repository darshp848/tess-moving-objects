"""Blind fast-range search of one field with the survey code, and the survey's standard picture for chosen peaks (rule: bright_rule.txt).
  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python -u -m review.reversed.bright_run SECTOR CAM CCD [X Y ...]
Writes review/reversed/bright_<field>.json (all forward and reversed peaks passing the cuts from z 6.5, and every saved peak within 200 px of each X Y)
and bright_<field>_<x>_<y>.png for the strongest forward peak within 30 px of each X Y. The cubes are deleted at the end."""
import sys, json, time, shutil, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT))
from search import load, clean, stack, report, vet
def main():
    sec, cam, ccd = map(int, sys.argv[1:4]); xy = [(float(a), float(b)) for a, b in zip(sys.argv[4::2], sys.argv[5::2])]; name = f's{sec:04}_{cam}_{ccd}'; t0 = time.time()
    d = load.main(sec, cam, ccd); print(f'{time.time()-t0:.0f}s loaded', flush=True)
    if not (d / 't_fast.json').exists(): clean.run(d, 'fast')
    print(f'{time.time()-t0:.0f}s cleaned', flush=True); stack.run(d, 'fast'); R = report.summary(d, 'fast', zmin=6.0); F = stack.Field(d, 'fast'); out = dict(field=name, tref=F.tref, t=[float(F.t[0]), float(F.t[-1])], bins=len(F.t), near={})
    slim = lambda h: {k: (v if not isinstance(v, (np.floating, np.integer)) else float(v)) for k, v in h.items() if k != 'vet'}
    for n in ('fwd', 'rev'): out[n] = [slim(h) for h in R[n] if h['good'] and h['z'] >= 6.5]
    for x, y in xy:
        out['near'][f'{x:.0f}_{y:.0f}'] = {n: [slim(h) for h in R[n] if np.hypot(h['x'] - x, h['y'] - y) < 200] for n in ('fwd', 'rev')}
        c = sorted([h for h in R['fwd'] if np.hypot(h['x'] - x, h['y'] - y) < 30], key=lambda h: -h['z'])
        if c:
            v = vet.picture(F, c[0], HERE / f'bright_{name}_{x:.0f}_{y:.0f}.png', 1, f'{name} fwd'); out['near'][f'{x:.0f}_{y:.0f}']['picture_of'] = dict(slim(c[0]), vet=v)
            print('PICTURE', name, x, y, 'z', round(c[0]['z'], 1), 'good', c[0]['good'], v, flush=True)
        else: print('NO forward peak within 30 px of', x, y, flush=True)
    json.dump(out, open(HERE / f'bright_{name}.json', 'w'), default=float)
    print(f'{time.time()-t0:.0f}s done', name, 'fwd', len(out['fwd']), 'rev', len(out['rev']), 'fwd z>=12:', [(round(h['x']), round(h['y']), round(h['z'], 1), round(float(np.hypot(h['vx'], h['vy'])), 2), [k['name'] for k in h.get('known', [])]) for h in out['fwd'] if h['z'] >= 12], flush=True)
    shutil.rmtree(d)


if __name__ == '__main__': main()
