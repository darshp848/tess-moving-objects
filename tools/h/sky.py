"""Sky track of one peak: cd WORKTREE; python REPO/tools/h/sky.py RESULT.json fwd INDEX(0..)   needs data/small/<field>/meta.json"""
import sys, json, numpy as np; sys.path.insert(0, '.')
from pathlib import Path
from search import geom, load
r = json.load(open(sys.argv[1])); h = r['peaks'][sys.argv[2]][int(sys.argv[3])]; s = 1 if sys.argv[2] == 'fwd' else -1
m = json.load(open(Path('data/small') / 's{sector:04}_{cam}_{ccd}'.format(**r) / 'meta.json')); b = np.array([q['btjd'] for q in m['bins']])
w = load.get_wcs(m); t = np.linspace(b[0], b[-1], 5); x, y = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']
T = geom.Tile(w, x, y, t, geom.observer(b), r['tref']); q = s * T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
print(f"z {h['z']:.2f} x {h['x']:.1f} y {h['y']:.1f} rate {np.hypot(h['vx'], h['vy']):.2f} delta {h['delta']:.1f}")
for a, (u, v), (c, d) in zip(t, w.all_pix2world(q, 0), q): print(f'  BTJD {a:.3f}  RA {u:.4f}  Dec {v:+.4f}   x {c:.1f} y {d:.1f}')
