"""Do catalogued asteroids cross the fast-range peaks more often than they cross shifted copies of the same tracks?

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python -u review/reversed/crossing.py SECTOR CAM CCD [...]

For every peak (z >= 6.5, passes the cuts, fast range) the time is added up during which a catalogued object is within
RAD px of the peak's path, weighted with its flux in units of a V = 20.5 source:  dose = sum 10^(-0.4 (V - 20.5)) * days.
A V = 20.5 source followed for the whole sector gives z of about 30 to 35, so z gained is roughly 1.3 * dose.
Objects the cleaning masks (V < 19 and faster than 20 px/day, search/clean.py) are left out; so is anything that
stays within 10 px for the whole sector (that is the object itself, counted as known elsewhere).
Controls: the same paths moved by +-100 and +-200 px in y.  Output: /home/user/work-r/reversed/cross/<field>.json
"""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import asteroids as A
import os
# second pass (z >= 7.5 only): CROSS_RAD=3 CROSS_ALL=1 CROSS_ZMIN=7.5 CROSS_OUT=cross3 also counts the masked bright asteroids and a wider radius
RAD = float(os.environ.get('CROSS_RAD', 1.5)); ALL = bool(os.environ.get('CROSS_ALL')); ZMIN = float(os.environ.get('CROSS_ZMIN', 6.5)); SHIFTS = (0, 100, -100, 200, -200)
OUT = Path('/home/user/work-r/reversed') / os.environ.get('CROSS_OUT', 'cross'); OUT.mkdir(exist_ok=True)


def time_inside(a, b, rad):
    """a: start offset (…, 2), b: change over the interval (…, 2); fraction of the interval with |a + b s| <= rad."""
    A2 = (b * b).sum(-1) + 1e-12; B = (a * b).sum(-1); C = (a * a).sum(-1) - rad * rad; D = B * B - A2 * C
    r = np.sqrt(np.maximum(D, 0)); s0 = np.clip((-B - r) / A2, 0, 1); s1 = np.clip((-B + r) / A2, 0, 1)
    return np.where(D > 0, s1 - s0, 0.)


def run(sec, cam, ccd, peaks):
    name = f's{sec:04}_{cam}_{ccd}'
    if not any(p['field'] == name and p['mode'] == 'fast' and p['good'] and p['z'] >= ZMIN for p in peaks): return
    O = A.objects(sec, cam, ccd); t, X, Y = O['t'], O['X'], O['Y']; dt = t[1] - t[0]; ob = O['obj']
    j = np.array([o['j'] for o in ob]); V = np.array([o['V'] for o in ob]); rate = np.array([o['rate'] for o in ob])
    use = (V < 22.5) & (ALL | ~((V < 19) & (rate > 20))); j, V, rate = j[use], V[use], rate[use]; Xs, Ys = X[:, j], Y[:, j]; fl = 10 ** (-.4 * (V - 20.5)); res = []
    for p in peaks:
        if p['field'] != name or p['mode'] != 'fast' or not p['good'] or p['z'] < ZMIN: continue
        q = A.peak_path(p, t, t[0], t[-1]); r = dict(dir=p['dir'], x=p['x'], y=p['y'], z=p['z'], speed=float(np.hypot(p['vx'], p['vy'])), is_known=p['is_known'])
        for sh in SHIFTS:
            rx, ry = Xs - q[:, :1], Ys - q[:, 1:] - sh; d = np.hypot(rx, ry); c = np.where(np.nanmin(d, 0) < 25)[0]
            c = c[~(np.nanmedian(d[:, c], 0) < 10)]
            a = np.stack([rx[:-1, c], ry[:-1, c]], -1); b = np.stack([rx[1:, c] - rx[:-1, c], ry[1:, c] - ry[:-1, c]], -1)
            tau = np.nansum(np.where(np.isfinite(a).all(-1) & np.isfinite(b).all(-1), time_inside(np.nan_to_num(a), np.nan_to_num(b), RAD), 0), 0) * dt
            k = tau > 0; r[f'dose{sh}'] = float((fl[c] * tau).sum()); r[f'n{sh}'] = int(k.sum()); r[f'max{sh}'] = float((fl[c] * tau).max(initial=0))
            if sh == 0: r['top'] = [dict(name=ob[np.where(use)[0][c[i]]]['name'], V=round(float(V[c[i]]), 2), rate=round(float(rate[c[i]]), 1), days=round(float(tau[i]), 3)) for i in np.argsort(-(fl[c] * tau))[:3] if tau[i] > 0]
        res.append(r)
    json.dump(dict(field=name, n_objects=int(use.sum()), n_V205=int((V < 20.5).sum()), peaks=res), open(OUT / f'{name}.json', 'w')); print(name, 'objects V<22.5 not masked', int(use.sum()), 'peaks', len(res), flush=True)


if __name__ == '__main__':
    P = json.load(open('/home/user/work-r/reversed/peaks.json')); a = list(map(int, sys.argv[1:]))
    for i in range(0, len(a), 3): run(*a[i:i + 3], P)
