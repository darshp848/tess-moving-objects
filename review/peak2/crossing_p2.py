"""Asteroid-crossing dose for the three TESS tracks of peak 2 (adapted from review/reversed/crossing.py; the asteroid paths
come from review/reversed/asteroids.py, the track from my own geometry file t3_tess_orbit_theirs.json).
dose = sum over catalogued objects of 10^(-0.4 (V - 20.5)) * days within RAD px of the track; z gained is about 1.3 * dose."""
import sys, json, os, numpy as np
os.environ.setdefault('TESS_KNOWN_CACHE', '/home/user/work-r/reversed/cache')
sys.path.insert(0, '/home/user/tess-moving-objects/review/reversed'); sys.path.insert(0, '/home/user/tess-moving-objects')
import asteroids as A
from crossing import time_inside
G = json.load(open('t3_tess_orbit_theirs.json')); out = {}
for sec, cam, ccd in ((19, 1, 2), (59, 1, 1), (73, 1, 4)):
    if len(sys.argv) > 1 and str(sec) not in sys.argv[1:]: continue
    fr = G[str(sec)]['frames']; ts = np.array([f['ts'] for f in fr]); px = np.polyfit(ts, [f['x'] for f in fr], 3); py = np.polyfit(ts, [f['y'] for f in fr], 3)
    O = A.objects(sec, cam, ccd); t, X, Y = O['t'], O['X'], O['Y']; dt = t[1] - t[0]; ob = O['obj']; q = np.c_[np.polyval(px, t), np.polyval(py, t)]
    j = np.array([o['j'] for o in ob]); V = np.array([o['V'] for o in ob]); rate = np.array([o['rate'] for o in ob]); r = dict(objects_on_chip=len(ob), track_first=q[0].round(1).tolist(), track_last=q[-1].round(1).tolist())
    for lab, rad, allm in (('rad1.5_unmasked_only', 1.5, False), ('rad3_all', 3., True)):
        use = (V < 22.5) & (allm | ~((V < 19) & (rate > 20))); jj, VV = j[use], V[use]; fl = 10 ** (-.4 * (VV - 20.5)); Xs, Ys = X[:, jj], Y[:, jj]
        for sh in (0, 100, -100, 200, -200):
            rx, ry = Xs - q[:, :1], Ys - q[:, 1:] - sh; d = np.hypot(rx, ry); c = np.where(np.nanmin(d, 0) < 25)[0]; c = c[~(np.nanmedian(d[:, c], 0) < 10)]
            a = np.stack([rx[:-1, c], ry[:-1, c]], -1); b = np.stack([rx[1:, c] - rx[:-1, c], ry[1:, c] - ry[:-1, c]], -1)
            tau = np.nansum(np.where(np.isfinite(a).all(-1) & np.isfinite(b).all(-1), time_inside(np.nan_to_num(a), np.nan_to_num(b), rad), 0), 0) * dt
            r[f'{lab}_dose{sh}'] = float((fl[c] * tau).sum())
            if sh == 0: r[f'{lab}_top'] = [dict(name=ob[np.where(use)[0][c[i]]]['name'], V=round(float(VV[c[i]]), 2), rate=round(float(rate[use][c[i]]), 1), days=round(float(tau[i]), 3)) for i in np.argsort(-(fl[c] * tau))[:3] if tau[i] > 0]
    near = [(o['name'], round(o['V'], 1), round(o['rate'], 1)) for o in ob if np.nanmedian(np.hypot(X[:, o['j']] - q[:, 0], Y[:, o['j']] - q[:, 1])) < 10]; r['catalogued_object_staying_within_10px'] = near
    out[f's{sec:04}_{cam}_{ccd}'] = r; print(sec, r, flush=True); json.dump(out, open('t4_crossing.json', 'w'), indent=1)
