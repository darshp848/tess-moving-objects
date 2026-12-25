"""Named isolated tracklets against our orbit: miss at their own time and the joint fit of pairs.py. named_tracklets.py ORBITS.json POSITIONS.json WORK OUT.json KEY NAME..."""
import sys, json, subprocess, numpy as np, screen_pos as sp; from pathlib import Path
O, P, W, OUT, KEY = sys.argv[1:6]; o = json.load(open(O))[KEY]; X, t0, U, S = sp.prep(o); L = sp.load(W + '/itf.npz'); key = np.char.strip(np.ascontiguousarray(L['key'][L['s']]).view('S12').ravel()); kept = []
for n in sys.argv[6:]:
    for i in np.flatnonzero(key == n.encode()): k = L['k'][i]; ok, r = sp.exact(L, i, X, t0, max(S[k], S[k + 1]), 0, 0); r['inside_limits'] = ok; r['limit'] = round(30 + 5 * r['S'], 1); kept.append(r)
json.dump({KEY: dict(lists=dict(itf=dict(kept=kept)))}, open(OUT + '.scr', 'w')); subprocess.run([sys.executable, Path(__file__).parent / 'pairs.py', O, OUT + '.scr', OUT + '.fit', P, W], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); F = {r['name']: r for r in json.load(open(OUT + '.fit'))}; out = []
for r in kept: f = F[r['key']]; out.append(dict(name=r['key'], date=r['date'], station=r['stn'], n=r['n'], miss_arcsec=r['sep'], one_sigma_long_arcsec=round(r['S'] / 3, 1), limit_arcsec=r['limit'], motion=r['v'], motion_differs=r['dv'], **{k: f.get(k) for k in ('rms_alone', 'rms_joint', 'ours_max_sigma', 'ours_chance', 'verdict')})); print(json.dumps(out[-1]))
json.dump(out, open(OUT, 'w'), indent=0)
