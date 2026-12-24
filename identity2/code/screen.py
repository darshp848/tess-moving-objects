"""Screen of RULES-Q: our cloud at the first, middle and last date of each published object. screen.py [GROUP...] -> work/screen.json"""
import sys, json, pickle, numpy as np, core
from concurrent.futures import ProcessPoolExecutor
W = core.DL.parent / 'work'; d = pickle.load(open(W / 'pub.pkl', 'rb')); M = pickle.load(open(W / 'mpc.pkl', 'rb')); C = dict(np.load('../data/clouds.npz')); GO = json.load(open('../data/ground_orbits.json')); nm, T, O, U = [], [], [], []
for n, v in d['pub'].items(): i = [0, len(v['t']) // 2, len(v['t']) - 1]; nm.append(n); T.append(v['t'][i]); O.append(v['obs'][i]); U.append(core.unit(v['ra'][i], v['dec'][i]))
for m in M: nm.append(m[0]); T.append(m[1]); O.append(core.earth(m[1])); U.append(m[2])
T, O, U = np.array(T), np.array(O), np.array(U); t, o = T.ravel(), O.reshape(-1, 3); LIM = .2
def places(X, t0): t1 = float(np.round(t0 - core.TG) + core.TG); X = np.r_[X[:3] + (t1 - t0) * X[3:], X[3:]]; D = core.look(X, t1, t, o, core.P, core.MASS); return D / np.linalg.norm(D, axis=1)[:, None]
deg = lambda c: np.degrees(np.arccos(np.clip(c, -1, 1)))
def run(k):
    one = k in GO; X = np.array([GO[k]['state']]) if one else C[k][:900 if len(C[k]) < 2000 else 2500]; t0 = GO[k]['epoch'] if one else float(C[k + '_t0']); Q = np.array([places(x, t0) for x in X]).astype(np.float32)      # draws, dates, 3
    s = np.array([deg(np.einsum('nk,k->n', Q[:, j], U.reshape(-1, 3)[j])).min() for j in range(len(t))]).reshape(-1, 3); gap = np.zeros(len(t))
    if not one:
        for j in range(len(t)): c = Q[:150, j] @ Q[:, j].T; c = np.sort(c, 1)[:, -2]; gap[j] = np.percentile(deg(c), 95)          # distance to the next draw: how coarse the cloud is there
    gap = gap.reshape(-1, 3); keep = (s <= LIM + gap).all(1); w = s.max(1); i = np.argsort(w)[:5]; return k, dict(kept=[(nm[j], s[j].round(3).tolist()) for j in np.where(keep)[0]], nearest=[(nm[j], round(float(w[j]), 2)) for j in i], coarse=float(np.median(gap).round(3)))
if __name__ == '__main__':
    ks = sys.argv[1:] or [k for k in C if not k.endswith('_t0')]; out = {}
    with ProcessPoolExecutor(4) as ex:
        for k, r in ex.map(run, ks): out[k] = r; print(k, 'kept', len(r['kept']), {s: sum(x[0][0] == s for x in r['kept']) for s in 'OGM'}, 'coarse', r['coarse'], 'nearest', r['nearest'][:3], flush=True)
    json.dump(out, open(W / f"screen_{ks[0]}.json", 'w'))
