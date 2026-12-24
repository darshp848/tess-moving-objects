#!/usr/bin/env python3
"""Where a ZTF orbit (chain of arc.py) falls on TESS CCDs, and which saved peaks of any branch lie there.  arc_where.py START.json CHAIN.pkl [DAYS]
Two-body orbits, seen from TESS. Local result files count too. Reports the 95% region; peaks count when inside it widened by 15 px, speed within 0.5 px/day."""
import sys, os, json, pickle, re, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [R, os.path.join(R, 'tools', 'b')]
import arc; from search import known, orbit
from tess_stars2px import tess_stars2px_function_entry as where
o = json.load(open(sys.argv[1])); ch = pickle.load(open(sys.argv[2], 'rb'))['chain']; ch = ch[np.random.default_rng(0).choice(len(ch), 300)]; P = arc.Path(o); span = float(sys.argv[3]) if len(sys.argv) > 3 else 2700; g = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, cwd=R).stdout
files = {}
for b in g('branch', '-r', '--format=%(refname:short)').split():
    if '/survey-' in b or b.endswith('/lead'):
        for f in g('ls-tree', '-r', '--name-only', b).split():
            m = re.search(r'results/part-[a-z0-9]+/s(\d{4})_(\d)_(\d)(_slow)?\.json$', f)
            if m: files.setdefault(tuple(map(int, m.groups()[:3])), {}).setdefault(m[4] or '', (b, f))
for s, d in sorted(known.sector_days().items()):
    a, b = known.day_btjd(d[0]) + 56999.5, known.day_btjd(d[-1]) + 57000.5
    if abs(a - P.t0) > span: continue
    try: T = known.tess(s)
    except Exception: continue
    m = np.linspace(a + .7, b - .7, 9); jd = m + 2400000.5; ob = np.array([np.ravel(T(t - 56999.5)) - np.ravel(known.sun_state(t + 2400000.5)[0]) for t in m]); U = P.sky(ch, m, ob); c = np.median(U, 0); c /= np.linalg.norm(c, axis=1)[:, None]; ra, de = known.unit2sky(c.T)
    w = where(np.arange(9), np.asarray(ra), np.asarray(de), trySector=s); hit = [(int(i), int(q), int(k), float(x) - 45, float(y) - 1) for i, sec, q, k, x, y in zip(w[0], w[3], w[4], w[5], w[6], w[7]) if sec == s]
    if not hit: continue
    L, W = [v * 3600 / 21 for v in orbit.region(U[:, 4].T)]; print(f'S{s}', [(h[1], h[2], round(h[3]), round(h[4])) for h in hit if h[0] in (0, 4, 8)], f'95% region {L:.0f} x {W:.0f} px', flush=True)
    for key in sorted({(s, h[1], h[2]) for h in hit}):
        for mode, (br, f) in files.get(key, {}).items():
            J = json.loads(g('show', f'{br}:{f}')); W_ = known.wcs_of(known.field(*key)); t = J['tref'] + 56999.5; ob1 = (np.ravel(T(J['tref'])) - np.ravel(known.sun_state(J['tref'] + 2457000)[0]))[None]; V = P.sky(ch, np.array([t]), ob1)[:, 0]; x, y = known.sky2pix(W_, *known.unit2sky(V.T)); ok = np.isfinite(x)
            if not ok.any(): continue
            for n, sg in (('fwd', 1), ('rev', -1)):
                for h in J['peaks'][n]:
                    q = np.hypot(x[ok] - h['x'], y[ok] - h['y']).min()
                    if q < 15: print('    ', key, mode or 'fast', n, 'z', round(h['z'], 1), 'x y', round(h['x'], 1), round(h['y'], 1), 'v', round(h['vx'], 2), round(h['vy'], 2), 'cuts', h['good'], f'nearest orbit {q:.1f} px; orbits span x {np.percentile(x[ok], 2.5):.0f}-{np.percentile(x[ok], 97.5):.0f} y {np.percentile(y[ok], 2.5):.0f}-{np.percentile(y[ok], 97.5):.0f}', br, [k['name'] for k in h.get('known', [])])
            print('      searched', key, mode or 'fast', br, flush=True)
