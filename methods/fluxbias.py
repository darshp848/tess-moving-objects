"""Flux read by search/vet.py (sum N / sum D) against the injected flux, on the true track. python -m methods.fluxbias DIR MODE TAG INJ"""
import search, json, sys, numpy as np
from pathlib import Path
from search import geom, stack, inject, clean

if __name__ == '__main__':
    d = Path(sys.argv[1]); mode, tag = sys.argv[2], sys.argv[3]; I = json.load(open(d / sys.argv[4])); I = I['faint'] if isinstance(I, dict) else I; rows = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
    F = stack.Field(d, mode, tag); G = np.load(d / f'norm_{mode}{tag}.npy'); b = F.meta['bins']; tr = (b[0]['btjd'] + b[-1]['btjd']) / 2; R = []
    for o in I:
        q = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr).path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
        if rows is not None:
            i = np.zeros(len(q), bool)
            for y0 in rows: i |= (q[:, 1] > y0 + 2) & (q[:, 1] < y0 + 125)
            if i.mean() < .5: continue
            q = np.where(i[:, None], q, -99)
        a, w, z = stack.score(F, q[None, :, 0], q[None, :, 1]); k = (q > 0).all(1) & (q < 2047).all(1)
        if w.sum() < .1 * len(F.t): continue
        c = q[k].mean(0); g = G[int(c[1]) // 128, int(c[0]) // 128]; f = 10 ** (-.4 * (o['V'] - inject.VT - inject.ZP)); R.append((o['rate'], a.sum() / w.sum() / np.sqrt(g) / f, z[0]))
    R = np.array(R); e = np.linspace(*(6, 18) if mode == 'fast' else (1, 6), 5); m = np.median(R[:, 1]); print(f'{d.name} {mode}: n {len(R)}, measured over injected flux: median {m:.3f} +- {1.25*R[:,1].std()/np.sqrt(len(R)):.3f} -> V reads {-2.5*np.log10(m):.2f} mag too faint; by speed', [(round(p, 1), round(q, 1), round(float(np.median(R[(R[:, 0] >= p) & (R[:, 0] < q), 1])), 3)) for p, q in zip(e, e[1:])], 'scatter', np.percentile(R[:, 1], [16, 84]).round(2))
