"""Light and forced S/N of every known object (V under 22.5, 1 to 6 px/day, on the chip all the time) at its JPL place in one CCD-sector, found by the search or not.
Not a blind detection. Called by refloor.run for jobs of kind "light". V - T = V_catalogue - (20.44 - 2.5 log10 flux)."""
import json, numpy as np
from types import SimpleNamespace
from search import clean
from search.known import load_known
from . import fixed


def main(d, out, mode='slow', lo=1., hi=6.2):
    meta = json.load(open(d / 'meta.json')); bins = clean.groups(meta, clean.CFG[mode]['hours']); t = np.array([np.mean([meta['bins'][i]['btjd'] for i in g]) for g in bins]); F = SimpleNamespace(meta=meta, mode=mode, t=t); K = load_known(meta['sector'], meta['cam'], meta['ccd']); X, L = [], []
    for o in K:
        if not (lo <= o['rate_px_day'] <= hi and o['V'] < 22.5 and o.get('src') == 'jpl') or len(o.get('track', [])) < 5: continue
        tr = np.array(o['track'], float)
        if tr[0, 0] > t[0] + 1.1 or tr[-1, 0] < t[-1] - 1.1: continue
        k = np.polynomial.Polynomial.fit(tr[:, 0], tr[:, 1], 7), np.polynomial.Polynomial.fit(tr[:, 0], tr[:, 2], 7); q = np.c_[k[0](t), k[1](t)]; e = max(abs(k[0](tr[:, 0]) - tr[:, 1]).max(), abs(k[1](tr[:, 0]) - tr[:, 2]).max())
        if q.min() < 8 or q.max() > 2039 or e > .15: continue
        X.append(q); L.append(dict(name=o['name'], V=o['V'], px_day=o['rate_px_day'], r=o['r_au'], x=o['x'], y=o['y']))
    R = [dict(a, **(b or {})) for a, b in zip(L, fixed.rescore(d, F, np.array(X), nctl=60))] if X else []
    for r in R:
        if r.get('flux', 0) > 0: r['VT'] = round(r['V'] - (20.44 - 2.5 * np.log10(r['flux'])), 2); r['VT_err'] = round(1.0857 * r['flux_err'] / r['flux'], 2)
        print(r, flush=True)
    json.dump(dict(sector=meta['sector'], cam=meta['cam'], ccd=meta['ccd'], mode=mode, objects=R), open(out, 'w'), default=float)
