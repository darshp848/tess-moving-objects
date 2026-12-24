"""Clumping, chip edges and the 128-px cleaning blocks: forward (no known object) against reversed, peaks passing the cuts.
  python review/reversed/clumps.py"""
import json, numpy as np, pandas as pd
P = pd.DataFrame(json.load(open('/home/user/work-r/reversed/peaks.json'))); P = P[P.good & ~((P.dir == 'fwd') & P.is_known)]
P['edge'] = P.apply(lambda r: min(min(q[0], q[1], 2047 - q[0], 2047 - q[1]) for q in r.ends + [[r.x, r.y]]), axis=1)
P['blk'] = np.minimum(np.minimum(P.x % 128, 128 - P.x % 128), np.minimum(P.y % 128, 128 - P.y % 128))
for mode in ('fast', 'slow'):
    for thr in (7.5, 6.5):
        for d in ('fwd', 'rev'):
            q = P[(P['mode'] == mode) & (P.z >= thr) & (P.dir == d)]; n = len(q); cl = 0; pairs = []
            for f, g in q.groupby('field'):
                X = g[['x', 'y']].values; D = np.hypot(*(X[:, None] - X[None]).transpose(2, 0, 1)) + 1e9 * np.eye(len(g)); cl += int((D.min(1) < 80).sum()) if len(g) > 1 else 0
                if thr == 7.5: pairs += [(f, tuple(X[i].round()), tuple(X[j].round())) for i in range(len(g)) for j in range(i) if D[i, j] < 80]
            print(f'{mode} z>={thr} {d}: n {n} | with another peak of the same list within 80 px: {cl} | path within 10 px of the chip edge or off it: {(q.edge < 10).sum()} ({(q.edge < 10).mean():.2f}) | within 8 px of a 128-px block border: {(q.blk < 8).sum()} ({(q.blk < 8).mean():.2f}; 0.23 expected for a flat spread)', pairs if thr == 7.5 else '')
