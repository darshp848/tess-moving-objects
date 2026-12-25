"""A34: chains that start from the pair of r images of 11 September 2018 (three/pred/A34.md, second way to count). link34c.py K N : copies K::N of 401 (copy 0 is the true place)"""
import sys; K, NN = int(sys.argv[1]), int(sys.argv[2]); sys.argv = ['x', 'none']
from link34b import *
CH = load(); ALL = {}
for c in CH:                                                    # sources of right brightness and shape, before any test for fixed ones
    q = path.geom(OA, [c.mjd + 2400000.5], 'W84')[0]; m0 = H + q['dm'] + path.COL[c.band]; r = c.R; sh = np.where(r[:, 2] >= 8, (r[:, 4] >= .7) & (r[:, 4] <= 1.4) & (r[:, 5] <= 1.6), (r[:, 4] >= .5) & (r[:, 4] <= 1.6) & (r[:, 5] <= 2.2)); ALL[c.name] = r[sh & (abs(r[:, 3] - m0) <= 1)]
moving(CH); A = [c for c in CH if '771867' in c.name]; Bb = [c for c in CH if '771865' in c.name]; E57 = [c for c in CH if c.night in (58366, 58368) and c.band in 'gr']; cd = np.cos(np.radians(13.7)); mA, mB = A[0].mjd, Bb[0].mjd; um = sorted({c.mjd for c in Bb + E57})
P0 = ours.place(OA, [mB + 2400000.5, mA + 2400000.5], 'W84'); mv = np.array([(P0[1]['ra'] - P0[0]['ra']) * cd, P0[1]['dec'] - P0[0]['dec']]) * 3600; print('motion between the two', mv.round(2))
SA = np.concatenate([ALL[c.name] for c in A]); SB = np.concatenate([ALL[c.name] for c in Bb]); from scipy.spatial import cKDTree
xy = lambda s: np.c_[s[:, 0] * cd, s[:, 1]] * 3600; tb = cKDTree(xy(SB)); PR = []
for a, x in zip(SA, xy(SA)):
    for j in tb.query_ball_point(x - mv, .7): PR.append((a, SB[j]))
print('sources', len(SA), len(SB), 'pairs with the motion', len(PR), flush=True); a0, d0 = sky(DR, mA); W = {}
for c in E57: W.setdefault(c.night, []).append(c)
def run(off):
    res = []; nt = 0
    for a, b in PR:
        ra, de = a[0] + off[0] / cd, a[1] + off[1]; q = np.hypot((a0 - ra) * cd, d0 - de) * 3600; i = int(q.argmin())
        if q[i] > 100: continue
        nt += 1; D = data([ra, b[0] + off[0] / cd], [de, b[1] + off[1]], [mA, mB], [max(.1, a[6]), max(.1, b[6])]); p, ch, ok = refit(D, DR[i])
        if not np.isfinite(ch) or ch - OA['chi2'] > MAX + 9: continue
        o = dict(p=p, F=F, o0=o0, cov=ours.cov(p, BASE + D, fr), epoch=t0); g = dict(zip(um, ours.place(o, np.array(um) + 2400000.5, 'W84'))); z = np.hypot((b[0] + off[0] / cd - g[mB]['ra']) * cd, b[1] + off[1] - g[mB]['dec']) * 3600
        if z > .4: continue
        L = [(a, mA), (b, mB)]; got = []
        for n, cs in W.items():
            best = None
            for c in cs:
                if not len(c.S): continue
                y = np.hypot((c.S[:, 0] + off[0] / cd - g[c.mjd]['ra']) * cd, c.S[:, 1] + off[1] - g[c.mjd]['dec']) * 3600; k = int(y.argmin())
                if y[k] <= 1. and (best is None or y[k] < best[0]): best = (y[k], c.S[k], c.mjd, c.name)
            if best: got.append(best)
        if len(got) < 2: continue
        L += [(x[1], x[2]) for x in got]; D2 = data([s[0] + off[0] / cd for s, _ in L], [s[1] + off[1] for s, _ in L], [m for _, m in L], [max(.15, s[6]) for s, _ in L]); p2, c2, _ = refit(D2, p); pr = float(X2.sf(c2, OA['dof'] + 4 + 2 * len(L)))
        if pr >= .01: res.append(dict(sep=[round(float(x[0]), 2) for x in got], images=[x[3] for x in got], p=round(pr, 3), chi2=round(float(c2), 1), a=[round(float(v), 5) for v in a[:3]]))
    return res, nt
rg = np.random.default_rng(21); OFF = [(0., 0.)]
for _ in range(400): r, f = rg.uniform(1, 20) / 60, rg.uniform(0, 2 * np.pi); OFF.append((r * np.cos(f), r * np.sin(f)))
out = []
for i in range(K, 401, NN):
    r, nt = run(OFF[i]); out.append((i, len(r), nt)); (i == 0 or r) and print(i, 'pairs tried', nt, r, flush=True)
json.dump(out, open(f'{S}/q/link34c_{K}.json', 'w')); print('copies', len(out), 'with a chain', sum(o[1] > 0 for o in out if o[0]), 'mean pairs', np.mean([o[2] for o in out]))
