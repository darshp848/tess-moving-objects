"""Same as `python -m search.field SECTOR CAM CCD PART [fast] [slow] [keep]`, with one saving: search.known.match works out the places of
all known objects once per field and keeps them, instead of once for every peak (it took 5 to 6 minutes of a field with many peaks).
Same functions, same limits, same numbers. Nothing in search/ is changed.      python survey-p/runfield.py test SECTOR CAM CCD  compares both."""
import os
for v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")      # before numpy, as search/__init__.py does
import sys, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from search import known, field
from scipy.interpolate import CubicSpline
old = known.match; keep = {}


def places(sector, cam, ccd, ref):
    out = []
    for z in known.load_known(sector, cam, ccd):
        vs = [(z['vx'], z['vy'])]
        if len(z.get('track', ())) > 1:
            A = np.array(z['track']); t = A[:, 0]
            if not t[0] - 1.5 <= ref <= t[-1] + 1.5: continue
            if len(t) > 3: X, Y = CubicSpline(t, A[:, 1])(ref), CubicSpline(t, A[:, 2])(ref)
            else: X, Y = np.interp(ref, t, A[:, 1]), np.interp(ref, t, A[:, 2])
            for hw in (3, 6):
                q = np.abs(t - ref) <= hw
                if q.sum() > 2: vs.append((np.polyfit(t[q], A[q, 1], 1)[0], np.polyfit(t[q], A[q, 2], 1)[0]))
        else:
            if not z['on_chip'][0] - .5 <= ref <= z['on_chip'][1] + .5: continue
            X, Y = z['x'] + z['vx'] * (ref - z['btjd_mid']), z['y'] + z['vy'] * (ref - z['btjd_mid'])
        out.append((z, X, Y, vs))
    return out


def match(sector, cam, ccd, ref, x, y, vx, vy, tol_px=6, tol_v=0.5):
    k = (sector, cam, ccd, ref)
    if k not in keep: keep.clear(); keep[k] = places(*k)
    out = []
    for z, X, Y, vs in keep[k]:
        s = float(np.hypot(X - x, Y - y))
        if s <= tol_px:
            dv = float(min(np.hypot(a - vx, b - vy) for a, b in vs))
            if dv <= tol_v: out.append({**z, 'sep_px': round(s, 2), 'dv': round(dv, 3)})
    return sorted(out, key=lambda z: z['sep_px'])


known.match = match
if __name__ == '__main__':
    if sys.argv[1] == 'test':
        import json
        a = list(map(int, sys.argv[2:5])); r = np.random.default_rng(1); K = known.load_known(*a); d = json.load(open(ROOT / 'results/part-p' / 's%04d_%d_%d.json' % tuple(a))) if len(sys.argv) < 6 else dict(tref=float(sys.argv[5])); n = same = hit = 0
        for z in r.choice(K, 60, replace=False):
            q = (*a, d['tref'], z['x'] + r.normal(0, 2), z['y'] + r.normal(0, 2), z['vx'] + r.normal(0, .2), z['vy'] + r.normal(0, .2)); u, v = old(*q), match(*q); n += 1; same += u == v; hit += bool(u)
        print(n, 'places,', same, 'equal,', hit, 'with a match')
    else:
        a = list(map(int, sys.argv[1:4])); part = sys.argv[4]; modes = [m for m in ('fast', 'slow') if m in sys.argv[5:]] or ['fast', 'slow']
        for m in modes: field.main(*a, part, keep=True, mode=m)
        if 'keep' not in sys.argv: field.tidy(*a)
