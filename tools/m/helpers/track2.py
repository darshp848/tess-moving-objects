"""Sky track (seen from TESS) of one peak, for session F's ident.py.  cd CODE worktree; python track.py sSSSS_C_D fast|slow X Y OUT.json"""
import json, sys, numpy as np
sys.path.insert(0, '.')
from search import geom, load
name, m, X, Y, out = sys.argv[1:6]; meta = json.load(open(f'data/small/{name}/meta.json')); w = load.get_wcs(meta); tb = np.array([b['btjd'] for b in meta['bins']]); obs = geom.observer(tb)
r = json.load(open(f"/home/user/tess-moving-objects/results/part-epoch2/{name}{'_slow' if m == 'slow' else ''}.json")); h = min((h for h in r['peaks']['fwd'] if h['good']), key=lambda h: np.hypot(h['x'] - float(X), h['y'] - float(Y))); tr = r['tref']
x, y = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']; ts = np.linspace(tb.min(), tb.max(), 9); T = geom.Tile(w, x, y, ts, obs, tr); p = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; s = w.all_pix2world(p, 0)
json.dump(dict(btjd=ts.tolist(), ra=s[:, 0].tolist(), dec=s[:, 1].tolist(), x=h['x'], y=h['y'], z=h['z'], delta=h['delta']), open(out, 'w')); print(h['x'], h['y'], h['z'], np.round(p, 1).tolist(), np.round(s, 4).tolist())
