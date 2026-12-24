"""python -m speed.compare OLD_DIR NEW_DIR NAME      final lists of two versions against the pass line (points 1 and 2 of SPEED.md)
python -m speed.compare planted OLD.json NEW.json   point 3"""
import json, sys, numpy as np
from search import report


def lists(d, mode): return {n: [h for h in H if h['good']] for n, H in report.summary(d, mode, zmin=6.0, known=False).items()}


def match(A, B):
    """For every peak of A the nearest in B: (dz, dpos, dv), weighted by the limits."""
    b = np.array([[h['z'], h['x'], h['y'], h['vx'], h['vy']] for h in B]).reshape(-1, 5); out = []
    for h in A:
        q = np.c_[abs(b[:, 0] - h['z']), np.hypot(b[:, 1] - h['x'], b[:, 2] - h['y']), np.hypot(b[:, 3] - h['vx'], b[:, 4] - h['vy'])]
        out.append(q[(q / [.1, .5, .1]).max(1).argmin()] if len(q) else [99, 99, 99])
    return np.array(out).reshape(-1, 3)


def main(old, new, name):
    ok = True; rep = {}
    for mode in ('fast', 'slow'):
        O, N = lists(old, mode), lists(new, mode)
        for n in ('fwd', 'rev'):
            A = [h for h in O[n] if h['z'] >= 6.5]; m = match(A, N[n]); bad = (m > [.1, .5, .1]).any(1); B = [h for h in N[n] if h['z'] >= 7.5]; k = match(B, O[n]); extra = [round(h['z'], 2) for h, q in zip(B, k) if (q > [.2, 1, .2]).any()]
            C = [h for h in N[n] if 6.5 <= h['z'] < 7.5]; add = int((match(C, O[n]) > [.2, 1, .2]).any(1).sum()) if C else 0
            r = dict(old=len(A), lost=[dict(z=round(h['z'], 2), x=round(h['x'], 1), y=round(h['y'], 1), nearest=q.round(2).tolist()) for h, q in zip(A, m[bad])] if 0 else [dict(z=round(A[i]['z'], 2), x=round(A[i]['x'], 1), y=round(A[i]['y'], 1), nearest=m[i].round(2).tolist()) for i in np.where(bad)[0]],
                     largest=m[~bad].max(0).round(3).tolist() if (~bad).any() else None, extra_over_7_5=extra, new_6_5_to_7_5=add, n75_old=sum(h['z'] >= 7.5 for h in A), n75_new=len(B)); rep[f'{mode} {n}'] = r; ok &= not bad.any() and not extra; print(name, mode, n, r)
    print(name, 'PASS' if ok else 'FAIL'); return ok, rep


def planted(a, b):
    A, B = json.load(open(a)), json.load(open(b)); ok = True
    for m in A:
        x, y = np.array(A[m]['z']), np.array(B[m]['z']); o, n = x >= 7.5, y >= 7.5; lo, ln = int((o & ~n).sum()), int((n & ~o).sum()); d = abs(lo - ln); good = d <= np.sqrt(lo + ln) and d <= .02 * len(x); ok &= bool(good); k = o & n
        print(f'{m}: planted {len(x)}, found old {o.sum()} new {n.sum()}; only old {lo}, only new {ln}; |dz| of those in both: median {np.median(abs(x-y)[k]):.4f} max {abs(x-y)[k].max():.3f}; peaks over 7.5 old {A[m]["over75"]} new {B[m]["over75"]}', 'PASS' if good else 'FAIL')
    print('planted', 'PASS' if ok else 'FAIL')


if __name__ == '__main__': planted(*sys.argv[2:4]) if sys.argv[1] == 'planted' else main(*sys.argv[1:4])
