"""C47: one night held fixed, the other nights near the sector read along the orbits left over. python held.py"""
import json, os, numpy as np, glist, gsum, zsum, cloud
no = 'C47'; J = [q for q in json.load(open(f'{zsum.S}{no}_obs.json')) if 59610 < q[0] < 59611]; P = []
for sd in range(200, 260):
    C = glist.make(no, n=4000, seed=sd); d = 0
    for t, a, b, _ in J: ra, de = C.places(t, 'g96'); d = np.maximum(d, np.hypot((ra - a) * np.cos(np.radians(b)), de - b) * 3600)
    P.append(np.unique(C.p[d < 1.5].round(10), axis=0))
    if sum(map(len, P)) > 1500 or (sd > 225 and sum(map(len, P)) > 500): break
P = np.concatenate(P); print('orbits', len(P), 'clouds', sd - 199, flush=True); g = np.random.default_rng(47); n = 30000; i, j, k = g.integers(len(P), size=(3, n)); Q = np.r_[P, P[i] + g.uniform(0, .5, (n, 1)) * (P[j] - P[k])]
C.p = Q; C.S = cloud.orbit.pack(C.fr, Q, np.zeros(len(Q))); C.span = 0; C.reach(60)
class R(gsum.Run):
    def __init__(s): s.no = no; s.C = glist.make(no); s.skip = {}; s.V = s.C.o['V']; s.L = [q for q in json.load(open(f'{zsum.S}cut/{no}/list.json')) if abs(q['t'] - s.C.mjd0) < 45 and not 59610 < q['t'] < 59611]; s.load(None); s.half = [a.shape[0] // 2 for a in s.A]
s = R(); T = [r['t'] for r in s.L]; ok = np.ones(len(Q), bool)
for t, a, b, _ in J: ra, de = C.places(t, 'g96'); ok &= np.hypot((ra - a) * np.cos(np.radians(b)), de - b) * 3600 < 2
X = []
for r, t in zip(s.L, T): z = np.load(s.p(r)); ra, de = C.places(t, 'g96'); X.append([(ra - z['ra']) * np.cos(np.radians(float(z['de']))) * 3600, (de - z['de']) * 3600])
X = np.array(X)[:, :, ok]; print('used', X.shape[2], 'spread', X.std(2).round(1).tolist())
def total(dx=0., dy=0.):
    o = sum(zsum.fine(s.A[f].ravel(), s.B[f].ravel(), np.array([[0, s.half[f]]]), (X[f, 0] + dx)[:, None].copy(), (X[f, 1] + dy)[:, None].copy()) for f in range(len(T))); return o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9))
z = total(); r, th = np.sqrt(g.uniform(900, 14400, 500)), g.uniform(0, 2 * np.pi, 500); c = np.array([total(a * np.cos(b), a * np.sin(b)).max() for a, b in zip(r, th)]); out = dict(nights=T, orbits=int(X.shape[2]), sn=round(float(z.max()), 2), as_high=int((c >= z.max()).sum()), moved=len(c), median=round(float(np.median(c)), 2), top=np.sort(c)[::-1][:5].round(2).tolist()); print(out); json.dump(out, open(f'{zsum.S}res/C47held.json', 'w'))
# different solutions: best member, then the best one more than 3 arcsec away on some night, and so on
old = {round(t, 3): (a, b) for t, a, b, _ in json.load(open(f'{zsum.S}{no}_obs.json'))}; left = np.ones(len(z), bool); el = {q: C.S['el'][q][ok] for q in ('a', 'e', 'i', 'r')}; sol = []
for _ in range(5):
    m = int(np.argmax(np.where(left, z, -9))); sol.append(dict(sn=round(float(z[m]), 2), places=[[round(float(np.load(s.p(r))['ra']) + X[f, 0, m] / 3600 / np.cos(np.radians(float(np.load(s.p(r))['de']))), 5), round(float(np.load(s.p(r))['de']) + X[f, 1, m] / 3600, 5)] for f, r in enumerate(s.L)], el={q: round(float(v[m]), 2) for q, v in el.items()})); left &= np.hypot(X[:, 0] - X[:, 0, m][:, None], X[:, 1] - X[:, 1, m][:, None]).max(0) > 3
    d = [round(float(np.hypot((p[0] - old[round(t, 3)][0]) * np.cos(np.radians(p[1])), p[1] - old[round(t, 3)][1]) * 3600), 1) if round(t, 3) in old else None for p, t in zip(sol[-1]['places'], T)]; print(sol[-1], 'distance from the first places', d)
out['solutions'] = sol; json.dump(out, open(f'{zsum.S}res/C47held.json', 'w'))
