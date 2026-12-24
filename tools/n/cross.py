"""Worker N: which catalogued asteroids cross my fast-range peaks of z >= ZMIN?  Rule of session R (`ALERT-FABLE.md` on `fable-review`, 14:21 UTC).
usage: cd /home/user/rev; python /path/tools/n/cross.py [ZMIN]     needs review/reversed/asteroids.py of `fable-review` in /home/user/rev and a link to search/
dose = sum over objects V < 22.5 of 10^(-0.4 (V - 20.5)) x days within RAD px of the path; a V 20.5 source on the path all sector gives z 30 to 40,
so z gained is about 1.3 x dose. `dose15`: 1.5 px, without the objects that the cleaning masks (V < 19 and over 20 px/day). `bright3`: days within 3 px of an object brighter than V 16 (the mask can be too small there).
Controls: the same path moved by 100 and 200 px up and down.  Writes results/part-c/cross_n.csv; fields already there are kept."""
import csv, json, sys, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = ['/home/user/rev/review/reversed', '/home/user/rev']
import asteroids as A
def inside(a, b, rad):
    q = (b * b).sum(-1) + 1e-12; B = (a * b).sum(-1); D = B * B - q * ((a * a).sum(-1) - rad * rad); r = np.sqrt(np.maximum(D, 0))
    return np.where(D > 0, np.clip((-B + r) / q, 0, 1) - np.clip((-B - r) / q, 0, 1), 0.)
zmin = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5; out = R / 'results/part-c/cross_n.csv'; H = 'field dir x y z px_day dose15 control15 bright3 nearest'.split()
old = list(csv.DictReader(open(out))) if out.exists() else []; have = {o['field'] for o in old}; new = []
for k in [tuple(map(int, r[:3])) for r in list(csv.reader(open(R / 'CLAIMS-N.csv')))[1:]]:
    n = f's{k[0]:04}_{k[1]}_{k[2]}'; f = next((R / 'results' / p / (n + '.json') for p in ('part-c', 'part-b', 'part-epoch2') if (R / 'results' / p / (n + '.json')).exists()), None)
    if n in have or not f: continue
    r = json.load(open(f)); P = [(d, h) for d in ('fwd', 'rev') for h in r['peaks'][d] if h['good'] and h['z'] >= zmin]
    if not P: continue
    O = A.objects(*k); t = O['t']; dt = t[1] - t[0]; ob = [o for o in O['obj'] if o['V'] < 22.5]; j = np.array([o['j'] for o in ob]); V = np.array([o['V'] for o in ob]); v = np.array([o['rate'] for o in ob]); X, Y = O['X'][:, j], O['Y'][:, j]; fl = 10 ** (-.4 * (V - 20.5)); masked = (V < 19) & (v > 20)
    for d, h in P:
        q = A.peak_path(dict(h, tref=r['tref']), t, t[0], t[-1]); res = []
        for sh in (0, 100, -100, 200, -200):
            rx, ry = X - q[:, :1], Y - q[:, 1:] - sh; D = np.hypot(rx, ry); c = np.where((np.nanmin(np.where(np.isfinite(D), D, 1e9), 0) < 40) & ~(np.nanmedian(np.where(np.isfinite(D), D, 1e9), 0) < 10))[0]
            a = np.stack([rx[:-1, c], ry[:-1, c]], -1); b = np.stack([np.diff(rx[:, c], axis=0), np.diff(ry[:, c], axis=0)], -1); g = np.isfinite(a).all(-1) & np.isfinite(b).all(-1)
            T = {rad: np.where(g, inside(np.nan_to_num(a), np.nan_to_num(b), rad), 0).sum(0) * dt for rad in (1.5, 3)}
            res.append((float((fl[c] * T[1.5])[~masked[c]].sum()), float(T[3][V[c] < 16].sum()), [(ob[c[i]]['name'], round(float(V[c[i]]), 1), round(float(T[1.5][i]), 2)) for i in np.argsort(-fl[c] * T[1.5] * ~masked[c])[:2] if T[1.5][i] > 0 and not masked[c][i]]))
        new.append(dict(zip(H, [n, d, round(h['x'], 1), round(h['y'], 1), round(h['z'], 1), round(float(np.hypot(h['vx'], h['vy'])), 1), round(res[0][0], 2), round(float(np.mean([s[0] for s in res[1:]])), 2), round(res[0][1], 2), '; '.join(f'{a} V {b} {c} d' for a, b, c in res[0][2])]))); print(*new[-1].values(), flush=True)
w = csv.DictWriter(open(out, 'w'), H); w.writeheader(); w.writerows(old + new)
