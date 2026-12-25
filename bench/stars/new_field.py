"""Region of the new-field test (BENCH-RULES.md, 25 December, 00:06 UTC): 512 x 512 px window on the 128 px grid with most known objects of V 20 to 22.5 and 1 to 6 px a day, by the catalog only.
Rule and ties as in bench/search/pickregion.py (used unchanged). new_field.py OURS_ROOT PICKREGION_DIR SECTOR CAM CCD OUT_DIR"""
import sys, json, numpy as np
from pathlib import Path
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import pickregion
from search import clean
sec, cam, ccd = map(int, sys.argv[3:6]); d = Path(sys.argv[1]) / f'data/s{sec:04}_{cam}_{ccd}'; o = Path(sys.argv[6]); o.mkdir(parents=True, exist_ok=True); m = json.load(open(d / 'meta.json')); t = np.array([b['btjd'] for b in m['bins']]); tref = (t[0] + t[-1]) / 2
L = [q for q in pickregion.slow(sec, cam, ccd, tref) if q['V'] >= 20]; x0, y0, n = pickregion.pick(L, 512); X, Y = max(x0 - 16, 0), max(y0 - 16, 0); a, b = min(x0 + 528, 2048), min(y0 + 528, 2048)
json.dump(dict(x0=x0, y0=y0, side=512, cut=dict(x0=X, y0=Y, x1=a, y1=b), known_in_region=n), open(o / 'region.json', 'w')); json.dump(dict(tref=tref, objects=L), open(o / 'known.json', 'w')); i = [k['bin'] for k in m['bins']]; json.dump(m, open(o / 'meta.json', 'w'))
c = np.load(d / 'cube.npy', mmap_mode='r'); np.save(o / 'cube_nofakes.npy', np.stack([c[k, Y:b, X:a] for k in i])); np.save(o / 'ref.npy', np.load(d / 'ref.npy')[Y:b, X:a]); print('region', x0, y0, 'known', n, 'of', len(L), 'bins', len(i), len(clean.groups(m, 3)))
