"""A second, fresh set of fakes for the extra test: same rule as the first (240 in the region, 60 at each V, random orbits), new seed. search/inject.py unchanged.
new_fakes.py OURS_ROOT FIELD_DIR OUT_DIR SEED Y0 X0 SIDE [fakes at each V, 60]   (window that is written, to save disk space; the fakes are drawn in the full region)"""
import sys, json, numpy as np
from pathlib import Path
ours, fd, od, seed = sys.argv[1:5]; WY, WX, WS = map(int, sys.argv[5:8]); EACH = int(sys.argv[8]) if len(sys.argv) > 8 else 60; sys.path[:0] = [str(Path(__file__).parent), ours]
import search.inject as inj, search.geom as geom
from search.load import get_wcs
fd, od = Path(fd), Path(od); od.mkdir(parents=True, exist_ok=True); meta = json.load(open(fd / 'meta.json')); g = json.load(open(fd / 'region.json')); x0, y0, N, c = g['x0'], g['y0'], g['side'], g['cut']; t = np.array([b['btjd'] for b in meta['bins']]); tref = (t[0] + t[-1]) / 2
for q in ('meta.json', 'known.json'):
    if not (od / q).exists(): (od / q).symlink_to((fd / q).resolve())


class R:      # places are drawn in the region instead of the whole chip
    def __init__(s): s.r = np.random.default_rng(int(seed)); s.normal = s.r.normal
    def uniform(s, a=0., b=1., size=None): return s.r.uniform([x0, y0], [x0 + N, y0 + N]) if (a, b, size) == (5, 2042, 2) else s.r.uniform(a, b, size)


r = R()
class NP:
    class random: default_rng = staticmethod(lambda _: r)
    def __getattr__(s, k): return getattr(np, k)
inj.np = NP(); out, add = [], {}
for V in (20., 21., 22., 22.5):
    o, a = inj.run(od, 'slow', EACH, 0, (V, V), stamps=list(range(max(0, y0 - 256), min(2048, y0 + N + 256), 128))); out += o
    for k, v in a.items(): add.setdefault(k, []).extend(v)
inj.np = np; cut = np.s_[..., WY - c['y0']:WY - c['y0'] + WS, WX - c['x0']:WX - c['x0'] + WS]; A = np.load(fd / 'cube_nofakes.npy', mmap_mode='r')[cut]; np.save(od / 'ref.npy', np.load(fd / 'ref.npy')[cut]); json.dump(dict(g, cut=dict(x0=WX, y0=WY, x1=WX + WS, y1=WY + WS)), open(od / 'region.json', 'w')); np.save(od / 'cube_nofakes.npy', A)
B = np.zeros(A.shape, 'f2')
for i, b in enumerate(meta['bins']):
    z = np.zeros((2060, 2060), 'f4')
    for cx, cy, k in add.get(b['bin'], []): z[cy - 5:cy + 6, cx - 5:cx + 6] += k
    B[i] = A[i].astype('f4') + z[WY:WY + WS, WX:WX + WS]
np.save(od / 'cube_fakes.npy', B); w = get_wcs(meta); obs = geom.observer(t)
for n, o in enumerate(out):
    P = geom.Tile(w, o['x'], o['y'], t, obs, tref).path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]; o.update(id=n, flux=10 ** (-.4 * (o['V'] - inj.VT - inj.ZP)), path=[[float(v) for v in q] for q in np.c_[t, P][::4]])
json.dump(dict(tref=tref, seed=int(seed), fakes=out), open(od / 'fakes.json', 'w')); print('fakes', len(out), 'seed', seed)
