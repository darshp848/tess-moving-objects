"""Blind recovery of injections from the FINAL list (cuts, then duplicates removed).  python -m search.evaluate DIR MODE"""
import sys, json, numpy as np
from . import inject, report, geom
from .stack import Field


def run(d, mode, thr=7.5):
    I = json.load(open(f'{d}/inj_{mode}.json')); F = Field(d, mode, '_inj'); P = json.load(open(f'{d}/peaks_{mode}_inj_fwd.json')); H = [h for h in report.localise(F, report.dedupe(F, P, 1, 6.0), 1) if h['good']]
    z = inject.match(I, {'all': dict(hits=H)}, mode, 0.); raw = inject.match(I, P, mode, 0.)
    V, R, fr = [np.array([o[k] for o in I]) for k in ('V', 'rate', 'frac')]; ok = z >= thr; out = dict(n=len(I), thr=thr, table=[], by_rate=[])
    print(f'{len(P)} tiles, {len(I)} injections on the CCD at mid-sector, all of them counted. z >= {thr} after cuts and duplicate removal')
    print('V from  to     n  found | n and found with at least 70% of the time on the CCD | any peak at 6 or more')
    for a in np.arange(20.5, 23, .25):
        k = (V >= a) & (V < a + .25); f = k & (fr >= .7)
        if k.any(): out['table'].append([a, a + .25, int(k.sum()), int(ok[k].sum()), int(f.sum()), int(ok[f].sum())]); print(f'{a:.2f} {a+.25:.2f} {k.sum():4d}  {ok[k].mean():.2f} | {f.sum():4d} {ok[f].mean():.2f} | {(raw[k] >= 6).mean():.2f}')

    def v50(k):
        """Logistic fit of recovery against V with a free ceiling."""
        from scipy.optimize import minimize
        def nll(p):
            q = np.clip(p[2] / (1 + np.exp((V[k] - p[0]) / abs(p[1]))), 1e-6, 1 - 1e-6) if 0 < p[2] <= 1 else np.full(k.sum(), 1e-6); return -np.log(np.where(ok[k], q, 1 - q)).sum()
        b = min((minimize(nll, [v, .15, c], method='Nelder-Mead') for v in (21.5, 22) for c in (.9, .98)), key=lambda r: r.fun).x
        g = np.linspace(20, 23.5, 3501); q = b[2] / (1 + np.exp((g - b[0]) / abs(b[1]))); return round(float(g[np.argmin(abs(q - .5))]), 2), round(float(b[2]), 2)
    allk = np.ones(len(V), bool); out['V50_all'] = v50(allk); out['V50_full_tracks'] = v50(fr >= .7); lo, hi = geom.REPORT[mode]; e = np.linspace(lo, hi, 4)
    print('V50 (50% of all), ceiling: all', out['V50_all'], ' tracks on chip 70% or more', out['V50_full_tracks'])
    for a, b in zip(e, e[1:]):
        k = (R >= a) & (R < b); out['by_rate'].append([round(a, 1), round(b, 1), int(k.sum()), *v50(k)]); print(f'  {a:.1f} to {b:.1f} px/day: n {k.sum()}, V50 {out["by_rate"][-1][3]}, ceiling {out["by_rate"][-1][4]}')
    m = (V < 21.25) & ~ok; print('missed brighter than 21.25 (x, y, V, px/day, on-chip share, raw z):', [(round(I[i]['x']), round(I[i]['y']), round(float(V[i]), 2), round(float(R[i]), 1), round(float(fr[i]), 2), round(float(raw[i]), 1)) for i in np.where(m)[0]])
    json.dump(out, open(f'{d}/completeness_{mode}.json', 'w'), default=float); return out


if __name__ == '__main__': run(*sys.argv[1:3])
