"""P1, round 2. Rule: P1r2/rule.md.   python survey-p/follow/p1look.py"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
import follow
from round3 import pushed
from scipy.signal import fftconvolve
if not pushed('P1r2'): raise SystemExit('places are not on origin/survey-p yet: no image is opened')
J = json.load(open(out('P1r2') / 'places.json')); P = json.load(open(out('P1r2') / 'cloud.json')); C = cloud_of(P, n=2000); g = {}; H2 = follow.HALF = 350.; rows = []
for v in J['places']: v['depth'] = v['usual_depth_G']; g.setdefault((v['archive'], v['image'][:12] if v['archive'] == 'G96' else v['image']), []).append(v)
ONLY = sys.argv[1:]
if ONLY: rows = [r for r in json.load(open(out('P1r2') / 'result.json'))['nights'] if r['archive'] not in ONLY]; g = {k: v for k, v in g.items() if k[0] in ONLY}
for k, Q in sorted(g.items(), key=lambda t: (t[0][0] != 'DECAM', t[1][0]['jd'])):
    Q.sort(key=lambda v: v['jd'])
    try: n = measure_night(Q, C, H2)
    except Exception as e: n = repr(e)[:160]
    if isinstance(n, str): rows.append(dict(night=Q[0]['utc'][:16], archive=k[0], note=n)); log(rows[-1]); continue
    pickle.dump(n, open(fi.W / 'nights' / f"P1r2_{n['utc'][:10]}_{k[0]}.pkl", 'wb')); a, b, pa = Q[len(Q) // 2]['ellipse95_used']; t = np.radians(pa); X, Y = n['X'], n['Y']; ins = lambda x, y: ((x * np.sin(t) + y * np.cos(t)) / (a + .5)) ** 2 + ((x * np.cos(t) - y * np.sin(t)) / (b + .5)) ** 2 <= 1; m = ins(X, Y); ok = np.isfinite(n['z']); us = float(ok[m].mean()); z = np.where(m, n['z'], np.nan); ex = lambda G: round(5 * 10 ** (.4 * (n['depth5'] - G)), 1); st = n['step']
    row = dict(night=n['utc'], archive=k[0], images=len(n['images']), others=n['others'], fwhm=n['fwhm'], depth5_G=n['depth5'], region=[a, b, pa], usable=round(us, 2), counts=bool(ex(21.6) >= 6 and us >= .5), expected_sn=[ex(21.6), ex(21.)], highest_sn=round(float(np.nanmax(z)), 1) if us else None, hits=[{q: c[q] for q in ('E', 'N', 'sn', 'G', 'ref_sn', 'sn_without_best', 'sig')} | {q: place_of(n, c)[q] for q in ('ra', 'dec', 'jd', 'sig', 'archive')} for c in n['cands'] if ins(c['E'], c['N']) and 20.6 < c['G'] < 22.6]); O = [c for c in n['cands'] if not ins(c['E'], c['N']) and 20.6 < c['G'] < 22.6]; row['spots_per_region_by_chance'] = round((len(O) + 1) / max((ok & ~m).sum(), 1) * (ok & m).sum(), 4)
    # wide source: mean of the point-source flux map in a circle, best place in the region against 300 regions elsewhere
    f = np.nan_to_num(n['f']); w = ok.astype(float); rg = np.random.default_rng(2); row['wide'] = {}
    for R in (5., 10.):
        r_ = int(R / st) + 1; q = np.hypot(*np.mgrid[-r_:r_ + 1, -r_:r_ + 1]) * st <= R; s, c = fftconvolve(f, q, 'same'), fftconvolve(w, q, 'same'); y = np.where(c > .6 * q.sum(), s / np.maximum(c, 1), np.nan); sd = 1.4826 * np.nanmedian(abs(y - np.nanmedian(y))); y = (y - np.nanmedian(y)) / sd; best = float(np.nanmax(y[m])) if np.isfinite(y[m]).any() else None; jj, ii = np.where(m); L = len(y); ct = []; tr = 0
        while best is not None and len(ct) < 300 and tr < 20000:
            tr += 1; dj, di = rg.integers(-jj.min(), L - jj.max()), rg.integers(-ii.min(), L - ii.max())
            if np.hypot(dj, di) * st < a: continue
            u = y[jj + dj, ii + di]
            if np.isfinite(u).mean() > .7: ct.append(np.nanmax(u))
        row['wide'][f'{R:.0f}'] = dict(best_in_region_sigma=None if best is None else round(best, 1), share_of_300_places_as_high=round(float((np.array(ct) >= best).mean()), 3) if ct else None, places=len(ct))
    rows.append(row); log(json.dumps(row, default=float)); dump(out('P1r2') / 'result.json', dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), nights=rows))
dump(out('P1r2') / 'result.json', dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), nights=rows)); print('DONE')
