"""Step A: fakes into the binned cube (before star removal), cut-outs for the other parts, truth lists.
Uses the unchanged functions of search/inject.py. inject.run draws positions with r.uniform(5, 2042, 2); here the draw is
limited to the region by giving run() a generator whose first range is replaced. Everything else (orbit, PRF, smear) is theirs.
usage: prep.py SECTOR CAM CCD SEED"""
import sys, json, numpy as np, shutil
from pathlib import Path
sys.path[:0] = ['/opt/b/ours', '/opt/b/search']
import search.inject as inj, search.geom as geom
from search import clean
from search.load import get_wcs
import pickregion
sec, cam, ccd, seed = map(int, sys.argv[1:5]); d = Path(f'/opt/b/ours/data/s{sec:04}_{cam}_{ccd}'); name = d.name; out = Path('/opt/b/data') / name; out.mkdir(parents=True, exist_ok=True)
meta = json.load(open(d / 'meta.json')); t = np.array([b['btjd'] for b in meta['bins']]); tref = (t[0] + t[-1]) / 2; SIDE = 1024; M = 128
L = pickregion.slow(sec, cam, ccd, tref); x0, y0, nk = pickregion.pick(L, SIDE); print(name, 'region', x0, y0, 'known', nk, 'of', len(L), flush=True)
X0, Y0 = max(0, x0 - M), max(0, y0 - M); X1, Y1 = min(2048, x0 + SIDE + M), min(2048, y0 + SIDE + M)
region = dict(x0=x0, y0=y0, side=SIDE, cut=dict(x0=X0, y0=Y0, x1=X1, y1=Y1), rule='1024 px window on the 128 px grid with most catalogued objects (V<=22.5, 1-6 px/day)', known_in_region=nk)
json.dump(region, open(out / 'region.json', 'w'), indent=1)

class RNG:
    """default_rng whose position draw uniform(5, 2042, 2) is mapped to the region; the V draw is replaced by a fixed value."""
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.V = None
    def uniform(s, a=0., b=1., size=None):
        if (a, b, size) == (5, 2042, 2): return s.r.uniform([x0, y0], [x0 + SIDE, y0 + SIDE])
        return s.r.uniform(a, b, size)
    def normal(s, *a): return s.r.normal(*a)
class NP:           # the numpy seen by inject.run, with our generator
    class random:
        g = RNG(seed)
        @staticmethod
        def default_rng(_): return NP.random.g
    def __getattr__(s, k): return getattr(np, k)
inj.np = NP()
allo = []; src = 'cube.npy'; strips = list(range(max(0, y0 - 256), min(2048, y0 + SIDE + 256), 128)); add = {}
for V in (20., 21., 22., 22.5):
    o, a = inj.run(d, 'slow', 60, seed, (V, V), stamps=strips)
    allo += o
    for k, v in a.items(): add.setdefault(k, []).extend(v)
assert len(allo) == 240
inj.np = np
shutil.copyfile(d / 'cube.npy', d / 'cube_inj.npy'); C = np.lib.format.open_memmap(d / 'cube_inj.npy', mode='r+')
for i, q in add.items():
    z = np.array(C[i], 'f4')
    for cx, cy, k in q: z[cy - 5:cy + 6, cx - 5:cx + 6] += k
    C[i] = z
C.flush()
w = get_wcs(meta); obs = geom.observer(t); idx = [b['bin'] for b in meta['bins']]
t3 = np.array([t[g].mean() for g in clean.groups(meta, 3)])
for n, o in enumerate(allo):
    T = geom.Tile(w, o['x'], o['y'], t, obs, tref); P = T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
    o.update(id=n, flux=10 ** (-.4 * (o['V'] - inj.VT - inj.ZP)), path=[[round(float(a), 4), round(float(b), 3), round(float(c), 3)] for a, b, c in np.c_[t, P][::4]])
json.dump(dict(tref=tref, seed=seed, note='x,y at tref in chip pixels (0-based, trimmed); path = [btjd, x, y] every 4th 1 h bin; interpolate linearly', fakes=allo), open(out / 'fakes.json', 'w'))
json.dump(allo, open(d / 'inj_slow.json', 'w'))
kn = [dict(o, in_region=bool(x0 <= o['xref'] < x0 + SIDE and y0 <= o['yref'] < y0 + SIDE)) for o in L]; json.dump(dict(tref=tref, objects=kn), open(out / 'known.json', 'w'))
for s, n in (('cube.npy', 'cube_nofakes.npy'), ('cube_inj.npy', 'cube_fakes.npy')):
    A = np.load(d / s, mmap_mode='r'); B = np.lib.format.open_memmap(out / n, mode='w+', dtype='f2', shape=(len(t), Y1 - Y0, X1 - X0))
    for i, k in enumerate(idx): B[i] = A[k, Y0:Y1, X0:X1]
    B.flush()
np.save(out / 'ref.npy', np.load(d / 'ref.npy')[Y0:Y1, X0:X1]); m = dict(meta); m['btjd'] = t.tolist(); m['tref'] = tref; m['groups_3h'] = [g.tolist() for g in clean.groups(meta, 3)]; m['btjd_3h'] = t3.tolist(); json.dump(m, open(out / 'meta.json', 'w'))
(out / 'README.md').write_text(f'''# {name}: data for search and star removal
All arrays are cut to chip rows {Y0}:{Y1}, columns {X0}:{X1} (trimmed 0-based chip pixels; column 0 = FITS column 45). Array element [i, r, c] is chip pixel y = r + {Y0}, x = c + {X0}.
The region where fakes lie at mid-sector and where results count is x {x0} to {x0+SIDE}, y {y0} to {y0+SIDE} (`region.json`); the rest is margin.
- `cube_nofakes.npy`, `cube_fakes.npy`: float16, {len(t)} bins of 1 hour, electrons per second. Each frame had `ref.npy` (one frame at mid-sector) and a smooth background (32 px cells) taken off, then the mean over the bin. Frames with quality flags other than stray light are left out. Absolute flux without background = cube + ref (ref still holds its own sky).
- `ref.npy`: that single frame, e/s, float32.
- `meta.json`: `btjd` = mid-time of each bin (TDB, spacecraft time, not barycentric), `bins` (frames n, background, noise), `wcs` header (full chip; `search.load.get_wcs(meta)` gives a WCS for trimmed chip pixels), `groups_3h` = indices of the 1 h bins in each 3 h bin and `btjd_3h`. The slow search uses the 3 h means.
- `fakes.json`: 240 fakes, 60 each at V 20, 21, 22, 22.5, seed {seed}. x, y at `tref` (chip pixels); vx, vy mean speed in px/day (straight-line fit); delta, va, vb, vr orbit; flux in e/s (V - T = 0.65, T 20.44 = 1 e/s); `path` = true chip place [btjd, x, y] at every 4th bin, interpolate linearly (error under 0.01 px). `frac` = share of time on the chip. Light: MAST PRF at the true sub-pixel place, smeared over each bin, 11 x 11 px.
- `known.json`: catalogued objects V <= 22.5, 1 to 6 px/day, on the chip at tref; `track` = [btjd, x, y] in chip pixels, `xref`, `yref` at tref, `in_region`.
- Exact path from the orbit: `geom.Tile(w, x, y, t, geom.observer(t), tref).path(delta, va, vb, vr=vr) + [x, y]` with `search/geom.py`.
The full chip versions are `/opt/b/ours/data/{name}/cube.npy` and `cube_inj.npy` (index with `bins[i]["bin"]`).
''')
(out / 'READY').write_text('ok\n'); print('READY', name, flush=True)
