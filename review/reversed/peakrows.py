"""One row per fast-range forward peak at z >= 7.5 without a known object: asteroid numbers for the final table.

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python -u review/reversed/peakrows.py OUT.json SECTOR CAM CCD [...]

Input: /home/user/work-r/reversed/peaks_all.json (collect.py ... all). Per peak:
  dose      time-weighted flux of catalogued, unmasked asteroids (V < 22.5) within 1.5 px of the path, in units of a V = 20.5 source for a day
  dose_shift  mean of the same for the path moved by +-100 and +-200 px
  bright    the brightest catalogued object with V < 17 that passes within 3 px of the path (name, V, days inside)
"""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import asteroids as A
from crossing import time_inside


def tau(Xs, Ys, q, sh, rad, dt):
    rx, ry = Xs - q[:, :1], Ys - q[:, 1:] - sh; d = np.hypot(rx, ry); c = np.where(np.nanmin(d, 0) < 25 + rad)[0]; c = c[~(np.nanmedian(d[:, c], 0) < 10)]
    a = np.stack([rx[:-1, c], ry[:-1, c]], -1); b = np.stack([rx[1:, c] - rx[:-1, c], ry[1:, c] - ry[:-1, c]], -1)
    return c, np.nansum(np.where(np.isfinite(a).all(-1) & np.isfinite(b).all(-1), time_inside(np.nan_to_num(a), np.nan_to_num(b), rad), 0), 0) * dt


def run(sec, cam, ccd, peaks):
    name = f's{sec:04}_{cam}_{ccd}'; P = [p for p in peaks if p['field'] == name and p['mode'] == 'fast' and p['dir'] == 'fwd' and p['good'] and p['z'] >= 7.5 and not p['is_known']]
    if not P: return []
    O = A.objects(sec, cam, ccd); t, X, Y = O['t'], O['X'], O['Y']; dt = t[1] - t[0]; ob = O['obj']; j = np.array([o['j'] for o in ob]); V = np.array([o['V'] for o in ob]); rate = np.array([o['rate'] for o in ob]); out = []
    f = (V < 22.5) & ~((V < 19) & (rate > 20)); br = V < 17
    for p in P:
        q = A.peak_path(p, t, t[0], t[-1]); r = dict(field=name, x=round(p['x'], 1), y=round(p['y'], 1)); d = []
        for sh in (0, 100, -100, 200, -200):
            c, ta = tau(X[:, j[f]], Y[:, j[f]], q, sh, 1.5, dt); d.append(float((10 ** (-.4 * (V[f][c] - 20.5)) * ta).sum()))
        r['dose'] = round(d[0], 2); r['dose_shift'] = round(float(np.mean(d[1:])), 2)
        c, ta = tau(X[:, j[br]], Y[:, j[br]], q, 0, 3., dt); k = np.where(ta > .01)[0]
        if len(k):
            i = k[np.argmin(V[br][c][k])]; o = [ob[m] for m in np.where(br)[0]][c[i]]; r['bright'] = f"{o['name']} V {o['V']:.1f}, {ta[i]:.2f} d"
        else: r['bright'] = ''
        out.append(r)
    print(name, len(out), flush=True); return out


if __name__ == '__main__':
    peaks = json.load(open('/home/user/work-r/reversed/peaks_all.json')); a = list(map(int, sys.argv[2:])); res = []
    for i in range(0, len(a), 3):
        try: res += run(*a[i:i + 3], peaks)
        except Exception as e: print('FAILED', a[i:i + 3], repr(e)[:200], flush=True)
        json.dump(res, open(sys.argv[1], 'w'))
