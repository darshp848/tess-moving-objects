"""Check passing tracks of the real search: catalogued objects on either chip, bright asteroids near the path, sky path, picture.
python -m gap.check SECTOR CAM A B [zmin]"""
import json, sys, numpy as np
from . import mosaic as M, find
from .run import OUT
from search import stack, vet
from search.load import get_wcs


def main(sec, cam, a, b, zmin=8.0, name='real', sign=1):
    nm = f's{sec:04}_{cam}_{a}{b}'; o = M.ROOT / nm; F = stack.Field(o, 'fast'); mb = json.load(open(M.ROOT / f's{sec:04}_{cam}_{b}' / 'meta.json')); f = M.v2b(F.meta, mb); R = json.load(open(OUT / f'{nm}_{name}.json')); out = []
    K = {k: json.load(open(M.ROOT.parent.parent / 'known' / f's{sec:04}_c{cam}_ccd{k}.json')) for k in (a, b)}
    for i, h in enumerate([h for h in R['peaks'] if h['cross'] and h['z'] >= zmin]):
        T = F.tile_of(h); q = sign * T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; P = {a: q + [M.OX, 0], b: np.stack(f(q[:, 0], q[:, 1]), -1)}; on = {a: q[:, 0] < 767, b: P[b][:, 0] > 0}; rows = []
        for k in (a, b):
            for z in K[k]:
                if len(z.get('track', [])) < 2: continue
                A = np.array(z['track']); x, y = [np.interp(F.t, A[:, 0], A[:, j], np.nan, np.nan) for j in (1, 2)]; d = np.where(on[k], np.hypot(x - P[k][:, 0], y - P[k][:, 1]), np.nan)
                if not np.isfinite(d).any(): continue
                near = np.nansum(d < 3) / 24; md = float(np.nanmedian(d))
                if (md < 12 and np.isfinite(d).sum() > 36) or near > 1 or (z['V'] < 17 and np.nanmin(d) < 6): rows.append(dict(chip=k, name=z['name'], V=z['V'], rate=z['rate_px_day'], median_px=round(md, 2), days_within_3px=round(near, 2), closest_px=round(float(np.nanmin(d)), 1)))
        w = get_wcs(F.meta); g = np.linspace(0, len(F.t) - 1, 9).astype(int); sky = w.all_pix2world(q[g], 0); vt = vet.picture(F, h, OUT / f'{nm}_{name}_{i+1}.png', sign, f'{nm} chips {h["chip"]}')
        r = dict(n=i + 1, x=h['x'], y=h['y'], vx=h['vx'], vy=h['vy'], delta=h['delta'], z=h['z'], chip=h['chip'], share=h['share'], seg=h['seg'], V=vt['V'], shape=vt['shape'], odd=vt['odd'], even=vt['even'], known=rows, sky=[[round(float(F.t[j]), 3), *np.round(s, 5).tolist()] for j, s in zip(g, sky)]); out.append(r); print({k: v for k, v in r.items() if k != 'sky'}); print('   sky', r['sky'][0], r['sky'][4], r['sky'][-1], flush=True)
    json.dump(out, open(OUT / f'{nm}_{name}_checked.json', 'w'), default=float, indent=1)


if __name__ == '__main__': main(*map(int, sys.argv[1:5]), *(map(float, sys.argv[5:6])))
