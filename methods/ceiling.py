"""How many injections have S/N over the threshold on their TRUE track, and how many of those the blind search returns."""
import search, json, sys, numpy as np
from search import stack, inject, geom, clean
from search.clib import direct
from methods.compare import load


def truth(d, tag, inj, P):
    F = stack.Field(d, 'fast', tag); b = F.meta['bins']; tr = (b[0]['btjd'] + b[-1]['btjd']) / 2; o2 = []
    for o in inj:
        T = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr); q = (T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']])[None]
        a, w, z = stack.score(F, q[..., 0], q[..., 1]); k = f"{min(int(o['x'])//256,7)*256}_{min(int(o['y'])//256,7)*256}"; v = P[k]; o2.append(((z[0] - v['mean']) / v['sd'], w[0].sum(), v['dmin']))
    return np.array(o2)


if __name__ == '__main__':
    d, tag, run, injf = sys.argv[1:5]; I = [o for o in json.load(open(injf))['faint'] if o['frac'] > .5]; raw = json.load(open(f'{run}/peaks_fast{tag}_fwd.json'))
    tz = truth(d, tag, I, raw); allz = inject.match(I, raw, 'fast', 5.); fw, _ = load(run, tag=tag); cz = inject.match(I, fw, 'fast', 5.); V = np.array([o['V'] for o in I]); rate = np.array([o['rate'] for o in I])
    for t in (7.5, 7.0):
        k = tz[:, 0] >= t; print(f'thr {t}: true-track S/N over it {k.sum()}, found before cuts {(k & (allz>=t)).sum()}, after cuts {(k & (cz>=t)).sum()}; found with true S/N below it {(~k & (cz>=t)).sum()}; low coverage among missed {(k & (cz<t) & (tz[:,1]<tz[:,2])).sum()}')
    k = np.where((tz[:, 0] >= 7.5) & (cz < 7.5))[0]
    for i in k: print('missed: V %.2f rate %.1f true z %.1f  matched before cuts %.1f after %.1f  delta %.1f vr %.4f x %.0f y %.0f' % (V[i], rate[i], tz[i, 0], allz[i], cz[i], I[i]['delta'], I[i]['vr'], I[i]['x'], I[i]['y']))
    k = cz > 0; print('refined minus true z, median', np.median(cz[k] - tz[k, 0]).round(2)); sn = tz[:, 0] * 10 ** (.4 * (V - 21.5))
    for a, b in ((6, 8), (8, 10), (10, 12), (12, 14), (14, 16), (16, 18)): m = (rate >= a) & (rate < b); print(f'rate {a}-{b}: S/N at V 21.5 on true track: median {np.median(sn[m]):.2f}  quartiles {np.percentile(sn[m],[25,75]).round(2)}  n {m.sum()}')
