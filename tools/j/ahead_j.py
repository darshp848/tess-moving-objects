"""Boxes for my open peaks in later sectors, with session P's cloud (tools/p/ahead.py on branch linker, unchanged).
python ahead_j.py FIELD MODE x,y[;x,y] SECTORS OUT.json"""
import json, sys
sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import ahead as A, from_peak as fp
f, m, xy, S, out = sys.argv[1:6]; S = list(map(int, S.split(',')))
F = fp.Small(f'/home/user/run/data/small/{f}', m); G = json.load(open(f'/home/user/run/results/part-a/{f}' + ('' if m == 'fast' else '_slow') + '.json')); R = []
A.headers(S)
for q in xy.split(';'):
    x, y = map(float, q.split(','))
    raw = [h for t in json.load(open(f'/home/user/run/data/small/{f}/peaks_{m}_fwd.json')).values() for h in t['hits'] if abs(h['x'] - x) < 1 and abs(h['y'] - y) < 1]
    h = max(raw, key=lambda h: h['z']); t = fp.convert(F, h); z = [p['z'] for p in G['peaks']['fwd'] if abs(p['x'] - x) < 1 and abs(p['y'] - y) < 1][0]
    t.update(h=h, delta=h['delta'], z=z, mode=m, key=['', m]); rows = A.ahead(t, S)
    for r in sorted(rows, key=lambda r: -r['frac']): print(f, m, q, 'z', round(z, 1), 'delta', round(h['delta'], 1), f"S{r['sector']} {r['cam']}-{r['ccd']}", 'share', r['frac'], 'x', r['x'], 'y', r['y'], 'v', r['v'], 'band', r['band'], flush=True)
    R.append(dict(peak=[f, m, x, y, z], line={k: float(v) for k, v in t['line'].items()}, rows=rows))
json.dump(R, open(out, 'w'), indent=1, default=float)
