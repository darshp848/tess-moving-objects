"""Not part of the rules: how the largest shift of a group changes when one night or one station is left out. python faint.py CODE FILE.psv OUT.json"""
import sys, json, numpy as np
sys.path.insert(0, sys.argv[1]); import run_splits as R
P = R.read(sys.argv[2]); out = []
def go(name, Q):
    if len(Q) < 5: return
    s = R.make(Q); p, c, cov = s.fit(); gr = np.r_[0, np.cumsum(np.diff(s.jd) > 60)]; J = (s.jac(p) / s.sg[:, :, None]).reshape(-1, 6); r = {}
    for j in range(gr.max() + 1):
        o = gr == j; E = np.zeros((s.n, 2, 2)); E[o, 0, 0] = 1 / s.sg[o, 0]; E[o, 1, 1] = 1 / s.sg[o, 1]; M = np.c_[J, E.reshape(-1, 2)]; sc = 1 / np.sqrt((M * M).sum(0)); V = np.linalg.pinv((M * sc).T @ (M * sc), rcond=1e-14) * np.outer(sc, sc); r[s.utc[o][0][:10]] = round(float(3 * np.sqrt(np.linalg.eigvalsh(V[6:, 6:])[1] * max(1., c / max(2 * s.n - 6, 1)))), 2)
    e = s.el(p); out.append(dict(left_out=name, positions=s.n, chi2=round(c, 2), a=round(float(e['a']), 3), largest_shift=max(r.values()), groups=r)); print(out[-1], flush=True)
go('nothing', P)
for n in sorted({(q['obsTime'][:10], q['stn']) for q in P}): go(' '.join(n), [q for q in P if (q['obsTime'][:10], q['stn']) != n])
for y in sorted({q['obsTime'][:4] for q in P}): go(y, [q for q in P if q['obsTime'][:4] != y])
for t in sorted({q['stn'] for q in P}): go('station ' + t, [q for q in P if q['stn'] != t])
json.dump(out, open(sys.argv[3], 'w'), indent=1)
