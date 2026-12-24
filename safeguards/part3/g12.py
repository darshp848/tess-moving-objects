"""G1, G1b and G2 on the downloaded bands. usage: g12.py NAME   (writes g12_NAME.json)"""
from common import *
from scipy.special import erf
from scipy.ndimage import median_filter
import rev
HALF = 2; SIG = .85
def band(tag, ccd):
    f = D / f'{tag}_{ccd}.npz'
    if not f.exists(): return None
    z = np.load(f); c = rev.sky_sub2(z['cube'][:, :, 44:2092]); return dict(c=c, t=z['t'], y0=int(z['y0']), nb=int(z['nb']), stray=z['stray'], cnt=z['cnt'], raw=z['cube'])
def frac1(lo, hi, c): return .5 * (erf((hi - c) / SIG / 2**.5) - erf((lo - c) / SIG / 2**.5))
def box(B, x, y, skip):
    """5 x 5 sum minus the median over +-24 bins of the same pixels; edge sums divided by the light share they hold"""
    c = B['c']; n, ny, nx = c.shape; f = np.full(n, np.nan); y = y - B['y0']; atedge = B['y0'] == 0; attop = B['y0'] + ny == 2048
    for b in range(n):
        if skip[b] or not np.isfinite(x[b] + y[b]): continue
        xi, yi = int(np.floor(x[b] + .5)), int(np.floor(y[b] + .5)); a0, a1, b0, b1 = max(yi - HALF, 0), min(yi + HALF + 1, ny), max(xi - HALF, 0), min(xi + HALF + 1, nx)
        if (yi - HALF < 0 and not atedge) or (yi + HALF + 1 > ny and not attop) or a1 <= a0 or b1 <= b0: continue
        s = frac1(a0 - .5, a1 - .5, y[b]) * frac1(b0 - .5, b1 - .5, x[b])
        if s < .4: continue
        w = c[max(0, b - 24):b + 25, a0:a1, b0:b1]; f[b] = (c[b, a0:a1, b0:b1] - np.median(w, 0)).sum() / s
    return f
def g1(path, own, F, bands, name=''):
    """path: BTJD -> x, y trimmed. bands: ccd -> band dict. Rule: a track with more than 20% of its bins above 300 F fails."""
    out = []
    for ccd, B in bands.items():
        t = B['t']; q = path(t); on = (q[:, 0] > -.5) & (q[:, 0] < 2047.5) & (q[:, 1] > -.9) & (q[:, 1] < 2047.5)
        for o2 in range(4):
            for ori in ('copied', 'mirrored'):
                x = mapped(q[:, 0], o2, ori); own_ = (np.abs(x - q[:, 0]) < 6) if ccd == own else np.zeros(len(t), bool); use = on & ~own_
                if use.sum() < 5: continue
                f = box(B, x, q[:, 1], ~use); g = np.isfinite(f); v = f[g]; cov = float(g.sum() / use.sum())
                if len(v) < 30: out.append(dict(ccd=ccd, output='ABCD'[o2], orient=ori, bins=len(v), coverage=round(cov, 3), status='not covered')); continue
                med = np.median(v); err = 1.2533 * 1.4826 * np.median(np.abs(v - med)) / len(v)**.5; k = 24; rm = np.array([np.median(v[i:i + k]) for i in range(0, max(1, len(v) - k + 1))]); fr = float(np.mean(v > 300 * F))
                out.append(dict(ccd=ccd, output='ABCD'[o2], orient=ori, bins=len(v), coverage=round(cov, 3), x_mid=round(float(np.median(x[g]))), median_over_F=round(float(med / F), 2), err_over_F=round(float(err / F), 2), best_day_over_F=round(float(rm.max() / F), 1),
                                best_day_btjd=round(float(t[g][min(len(v) - 1, rm.argmax() + k // 2)]), 2), p95_over_F=round(float(np.percentile(v, 95) / F), 1), frac_above_300F=round(fr, 4), status='flag' if fr > .2 else 'ok' if cov >= .8 else 'not covered'))
    return out
def own_flux(name, P, F, B):
    """matched-filter flux of the peak from its own band, total and per output (G2)"""
    q = P(B['t']); v = q[(q[:, 0] > 0) & (q[:, 0] < 2047), 0]; x0 = int(max(44, v.min() - 116)); x1 = int(min(2092, v.max() + 204))
    r = rev.clean(dict(cube=B['raw'][:, :, x0:x1], t=B['t'], y0=B['y0'], xlo=x0)); xr = q[:, 0] + 44; yr = q[:, 1]; inn = (q[:, 0] > 2) & (q[:, 0] < 2045)
    z0 = ~(r['st'] > 0); r['num'][z0] = 0; r['den'][z0] = 0                      # a rest of one or two bins after a gap has no noise estimate
    if B['y0'] == 0:                                                             # rows below the CCD carry no weight, so tracks at row 0 use the light that is there
        r['num'], r['den'] = [np.pad(r[k], ((0, 0), (5, 0), (0, 0))) for k in ('num', 'den')]; r['y0'] = -5
    rng = np.random.default_rng(1); Z = []; ny = r['num'].shape[1]
    while len(Z) < 1500:
        dx, dy = rng.uniform(x0 + 4 - xr[inn].min(), x1 - 5 - xr[inn].max()), rng.uniform(r['y0'] + 4 - yr[inn].min(), r['y0'] + ny - 5 - yr[inn].max())
        if abs(dx) < 15 and abs(dy) < 15: continue
        s, d = rev.stack(r, xr + dx, yr + dy, inn)
        if d > 0: Z.append(s / d**.5)
    sp = 1.4826 * np.median(np.abs(Z - np.median(Z))); n, ins = rev.interp(r['num'], xr, yr, r); d, _ = rev.interp(r['den'], xr, yr, r); ins &= inn
    def m(k): S, Q = n[k].sum(), d[k].sum(); return dict(bins=int(k.sum()), flux=round(float(S / Q), 3), err=round(float(sp / Q**.5), 3), sn=round(float(S / Q**.5 / sp), 1)) if Q > 0 else None
    o = ridx(q[:, 0])[0]; return dict(null_spread=round(float(sp), 2), frames=int(B['cnt'].sum()), total=m(ins), sides={'ABCD'[k]: m(ins & (o == k)) for k in np.unique(o[ins])})
if __name__ == '__main__':
    name = sys.argv[1]; P = Path_(name); F = P.h['vet']['flux']; T = []; S2 = None
    for c in (1, 2, 3, 4):
        B = band(name, c)
        if B is None: print(name, 'no band for CCD', c); continue
        if c == P.ccd: S2 = own_flux(name, P, F, B)
        B.pop('raw'); T += g1(P, P.ccd, F, {c: B}); print(name, 'ccd', c, 'bins', len(B['t']), 'of', B['nb'], flush=True); del B
    st = [r['status'] for r in T]; res = [r for r in T if 'median_over_F' in r]; m = max(res, key=lambda r: r['median_over_F']); d = max(res, key=lambda r: r['best_day_over_F'])
    side = [v for v in S2['sides'].values() if v] if S2 else []
    if len(side) < 2: g2 = 'not testable'
    else: a, b = side[:2]; g2 = 'pass' if min(a['sn'], b['sn']) > 3 and abs(a['flux'] - b['flux']) < 3 * np.hypot(a['err'], b['err']) else 'fail'
    out = dict(name=name, sector=P.sec, ccd=P.ccd, F_json=F, ends_miss=P.ends_miss, tracks=len(T), G1='flag' if 'flag' in st else 'pass' if set(st) == {'ok'} else 'no flag, not all covered', not_covered=[f"{r['ccd']}{r['output']} {r['orient']}" for r in T if r['status'] == 'not covered'],
               largest_frac_above_300F=max(r['frac_above_300F'] for r in res), brightest_median=m, brightest_day=d, G2=g2, own=S2, all=T)
    (HERE / f'g12_{name}.json').write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != 'all'}, indent=1))
    for r in sorted(res, key=lambda r: -r['best_day_over_F'])[:8]: print(json.dumps(r))
