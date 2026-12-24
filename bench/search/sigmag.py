"""Would KBMOD's clipped sigma-G filter help our list?  usage: sigmag.py NAME   (ours-venv, TESS_FAST=1)
For every signal of our search before the cuts, the light curve along its path is read, points more than 2 sigma-G from the median are
dropped (percentiles 25 and 75, KBMOD's defaults; written from the paper, Smotherman et al. 2021) and the S/N is summed again.
Variants: A our list as it is; B our cuts, ranked by the clipped S/N; C sigma-G in place of our cuts; D no cuts, no clipping."""
import sys, json, numpy as np
sys.path[:0] = ['/opt/b/ours', '/home/user/tess-moving-objects/bench/search']
import compare as C
from search import stack, inject, clean
from search.clib import direct


def clip(F, H, sign):
    out = []; T = len(F.t); g = np.arange(T, dtype='i4')
    for h in H:
        Q = F.tile_of(h); X, Y = Q.paths(np.array([h['delta']]), np.array([h['va']]), np.array([h['vb']])); a, b = direct(F.N, F.D, sign * X + h['x'], sign * Y + h['y'], g, T, clean.UN, clean.UD); a, b = a[0], b[0]; ok = b > 1e-3; l = a[ok] / np.sqrt(b[ok])
        q1, m, q3 = np.percentile(l, [25, 50, 75]); s = .7413 * (q3 - q1); k = abs(l - m) < 2 * s; out.append(dict(h, z=float(a[ok][k].sum() / np.sqrt(b[ok][k].sum()) / h['u']), n=int(k.sum()), nall=int(ok.sum())))
    return [h for h in out if h['n'] >= T // 2]


def main(name):
    R = C.region(name); L = C.ours(name, R); I = json.load(open(f'/opt/b/data/{name}/fakes.json'))['fakes']; V = np.array([o['V'] for o in I]); d = f'/opt/b/ours/data/{name}'; Ff, Fr = stack.Field(d, 'slow', '_inj'), stack.Field(d, 'slow', '')
    P = dict(A=(L['fwd'], L['rev']), B=(clip(Ff, L['fwd'], 1), clip(Fr, L['rev'], -1)), C=(clip(Ff, L['fwd_nocuts'], 1), clip(Fr, L['rev_nocuts'], -1)), D=(L['fwd_nocuts'], L['rev_nocuts'])); out = {}
    zA = C.found(I, P['A'][0])
    for k, (f, r) in P.items():
        z = C.found(I, f); out[k] = dict(n_rev=len(r)); s = V >= 21
        for n in (0, 1, 2, 5):
            t = C.limit(r, n); out[k][str(n)] = dict(limit=round(t, 2), **C.table(I, z, t), k_minus_A=C.boot(z[s] >= t, zA[s] >= C.limit(P['A'][1], n)))
    json.dump(out, open(f'/opt/b/search/{name}/sigmag.json', 'w'), indent=1); return out


if __name__ == '__main__':
    for k, v in main(sys.argv[1]).items(): print(k, json.dumps(v))
