"""How much of a planted flux comes back in Z1? Planted at the median displaced place and at 11 others, exact place, no search."""
from run_a14 import *
import contextlib, io, shutil
with contextlib.redirect_stdout(io.StringIO()): Q, ok, psi, phi, E, N, t, why, bad = prepare('Z1')
r = json.load(open('a14.json'))['Z1']; b, f = r['best_orbit'], r['flux']; s = nights.Sum(psi, phi, E[:, [b]], N[:, [b]], t); o = np.argsort(r['displaced_all']); tot = []
for j in [o[60]] + list(o[5:115:10]):
    c = CTL[j]; shutil.rmtree(W + 'inj_Z1', ignore_errors=True)
    p2, f2 = with_source(Q, ok, 'Z1', E[:, b] + c[0], N[:, b] + c[1], f, psi.shape[1] // 2); s2 = nights.Sum(p2, f2, E[:, [b]], N[:, [b]], t); a0, b0 = [q.sum() for q in s.read(E[:, [b]] + c[0], N[:, [b]] + c[1])]; a1, b1 = [q.sum() for q in s2.read(E[:, [b]] + c[0], N[:, [b]] + c[1])]
    tot.append(((a1 - a0 * b1 / b0) / b1 / f, a0 / b0**.5, a1 / b1**.5, f * b1**.5)); print(c, 'share of flux back %.2f, exact S/N before %.2f after %.2f, expected %.2f' % tot[-1], flush=True)
print('mean share back %.2f' % np.mean([q[0] for q in tot]))
