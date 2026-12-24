"""A8 in Sector 44 (camera 1 CCD 4): a targeted place, no survey JSON. Path = the eight sky points of results/records/scratch/s2/track_s44.json (branch lead), smooth curve through them.
The path runs along the rows (y 1806 to 1447), so the bands are taken in pieces. F = 0.84 e/s (V 21.27 of s2peak.md). Writes g12_A8_S44.json and, with g34, g34_A8_S44.json."""
from common import *; import g12
from scipy.interpolate import CubicSpline
F = 10**(.4 * (20.44 - (21.27 - .65)))
class P44:
    sec, ccd, ends_miss = 44, 4, None
    def __init__(s):
        k = np.array(json.loads(subprocess.check_output(['git', 'show', 'origin/lead:results/records/scratch/s2/track_s44.json'], cwd=HERE)))
        s.w = wcs(44, 4); s.k = k; xy = s.w.all_world2pix(k[:, 1:3], 0); s.f = CubicSpline(k[:, 0], xy); s.lo, s.hi = k[0, 0] - 1.4, k[-1, 0] + 1.4; s.tref = float((s.lo + s.hi) / 2); s.half = float((s.hi - s.lo) / 2)
    def __call__(s, t): return s.f(np.asarray(t))
if __name__ == '__main__':
    P = P44(); q = P(np.linspace(P.lo, P.hi, 300)); print('x', q[0, 0], q[-1, 0], 'y', q[0, 1], q[-1, 1], 'points', P(P.k[:, 0]).round(1).tolist(), flush=True)
    edges = np.linspace(P.lo, P.hi, 5); ALL = {}
    for i in range(4):
        a, b = edges[i], edges[i + 1]; yy = P(np.linspace(a - .1, b + .1, 50))[:, 1]; lo, hi = yy.min() - 24, yy.max() + 24; m = int(np.ceil((hi - lo) / 32)) * 32; y0 = int((lo + hi) / 2 - m / 2)
        for c in (1, 2, 3, 4):
            tag = f'A8_S44p{i}'; f = D / f'{tag}_{c}.npz'
            if not f.exists(): subprocess.run([sys.executable, str(HERE / 'fetch.py'), tag, '44', str(c), str(y0), str(y0 + m), 'hourly', '4'], cwd=HERE)
            B = g12.band(tag, c); B.pop('raw'); t = B['t']; q = P(t); use0 = (t >= a) & (t < b)
            for o2 in range(4):
                for ori in ('copied', 'mirrored'):
                    x = mapped(q[:, 0], o2, ori); own = (np.abs(x - q[:, 0]) < 6) if c == P.ccd else np.zeros(len(t), bool); use = use0 & ~own; v = g12.box(B, x, q[:, 1], ~use); ALL.setdefault((c, o2, ori), []).append((int(use.sum()), v[np.isfinite(v)], t[np.isfinite(v)]))
            del B; f.unlink()
        print('piece', i, 'rows', y0, y0 + m, flush=True)
    T = []
    for (c, o2, ori), L in ALL.items():
        n = sum(l[0] for l in L); v = np.concatenate([l[1] for l in L]); tt = np.concatenate([l[2] for l in L])
        if n < 30: continue
        med = np.median(v); err = 1.2533 * 1.4826 * np.median(np.abs(v - med)) / len(v)**.5; rm = np.array([np.median(v[i:i + 24]) for i in range(len(v) - 23)]); fr = float(np.mean(v > 300 * F)); cov = len(v) / n
        T.append(dict(ccd=c, output='ABCD'[o2], orient=ori, bins=len(v), coverage=round(cov, 3), median_over_F=round(float(med / F), 2), err_over_F=round(float(err / F), 2), best_day_over_F=round(float(rm.max() / F), 1), best_day_btjd=round(float(tt[rm.argmax() + 12]), 2), frac_above_300F=round(fr, 4), status='flag' if fr > .2 else 'ok' if cov >= .8 else 'not covered'))
    st = [r['status'] for r in T]
    o = dict(name='A8_S44', sector=44, ccd=4, F_json=F, tracks=len(T), G1='flag' if 'flag' in st else 'pass' if set(st) == {'ok'} else 'no flag, not all covered', not_covered=[f"{r['ccd']}{r['output']} {r['orient']}" for r in T if r['status'] == 'not covered'], largest_frac_above_300F=max(r['frac_above_300F'] for r in T), brightest_median=max(T, key=lambda r: r['median_over_F']), brightest_day=max(T, key=lambda r: r['best_day_over_F']), G2='not testable', own=dict(total=None, sides=None, null_spread=None), all=T)
    (HERE / 'g12_A8_S44.json').write_text(json.dumps(o, indent=1)); print(json.dumps({k: v for k, v in o.items() if k != 'all'}, indent=1))
