import search, json, sys, numpy as np
from pathlib import Path
from search import inject, clean, stack, geom, cuts
if __name__ == '__main__':
    d = Path(sys.argv[1]); mode = sys.argv[2]; t = '_c'; clean.CFG[mode].update(premask=0, grow=1.); O = Path('/home/user/runs/ceil'); O.mkdir(exist_ok=True)
    if not (O / f'{d.name}_{mode}.json').exists():
        I = inject.run(d, mode, 300, seed=77, mags=(20.5, 22.3), dst='cube_c.npy'); json.dump(I, open(O / f'{d.name}_{mode}.json', 'w')); clean.run(d, mode, 'cube_c.npy', 4, t); (d / 'cube_c.npy').unlink(); (O / d.name).mkdir(exist_ok=True); stack.run(d, mode, signs=(1,), tag=t, out=O / d.name)
    I = json.load(open(O / f'{d.name}_{mode}.json')); P = json.load(open(O / d.name / f'peaks_{mode}{t}_fwd.json')); F = stack.Field(d, mode, t); b = F.meta['bins']; tr = (b[0]['btjd'] + b[-1]['btjd']) / 2; Z = []
    for o in I:
        T = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr); q = (T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']])[None]; z = stack.score(F, q[..., 0], q[..., 1])[2][0]; v = P[f"{min(int(o['x'])//256,7)*256}_{min(int(o['y'])//256,7)*256}"]; u = np.interp(o['rate'], np.linspace(*F.cfg['rate'], 5), v['sd']); Z.append((z - v['mean']) / u)
    Z = np.array(Z); a = inject.match(I, P, mode, 0.); c = inject.match(I, P, mode, 0., need=lambda h, v: cuts.good(h, mode=mode)); V = np.array([o['V'] for o in I]); R = np.array([o['rate'] for o in I]); w = inject.match(I, P, mode, 0., tol_x=6, tol_v=1.)
    for t0 in (7.5, 7.): k = Z >= t0; print(f'over {t0} on the true track {k.sum()} of {len(I)}; found by the search {(k&(a>=t0)).sum()}, after the cuts {(k&(c>=t0)).sum()}; found though the true track is below {(~k&(c>=t0)).sum()}; wider match (6 px, 1 px/day) {(k&(w>=t0)).sum()}')
    k = np.where((Z >= 7.5) & (c < 7.5))[0]
    for i in k: print('  lost: V %.2f, %.1f px/day, x %.0f y %.0f, true z %.1f, matched before cuts %.1f, after %.1f, wide %.1f' % (V[i], R[i], I[i]['x'], I[i]['y'], Z[i], a[i], c[i], w[i]))
    e = np.array([1, 2, 3, 4.5, 6.01]) if mode == 'slow' else np.array([6, 10, 14, 18.1]); print('by speed: reachable, found', [(float(p), int(((R >= p) & (R < q) & (Z >= 7.5)).sum()), int(((R >= p) & (R < q) & (Z >= 7.5) & (c >= 7.5)).sum())) for p, q in zip(e, e[1:])]); print('refined minus true z, median %.2f' % np.median((c - Z)[c > 7.5]))
