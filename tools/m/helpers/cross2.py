"""Crossing asteroids on the fast forward peaks of one field (method and code of review/reversed on fable-review). cross.py NAME [zmin]"""
import sys, json, os, numpy as np
from pathlib import Path
sys.path.insert(0, '/home/user/run-e71511d'); sys.path.insert(0, '/home/user/mlog/rev')
src = Path('/home/user/mlog/rev/asteroids.py').read_text().replace("ROOT = Path(__file__).resolve().parents[2]", "ROOT = Path('/home/user/run-e71511d')").replace('/home/user/work-r/reversed', '/home/user/mlog/rev/out'); Path('/home/user/mlog/rev/out/ast').mkdir(parents=True, exist_ok=True); Path('/home/user/mlog/rev/asteroids_m.py').write_text(src)
import asteroids_m as A
src = Path('/home/user/mlog/rev/crossing.py').read_text().replace('import asteroids as A', 'import asteroids_m as A').replace('/home/user/work-r/reversed', '/home/user/mlog/rev/out'); Path('/home/user/mlog/rev/crossing_m.py').write_text(src)
os.environ['CROSS_ZMIN'] = sys.argv[2] if len(sys.argv) > 2 else '7.5'; os.environ['CROSS_RAD'] = '3'; os.environ['CROSS_ALL'] = '1'
import crossing_m as C
n = sys.argv[1]; r = json.load(open(f'/home/user/run-e71511d/results/part-epoch2/{n}.json'))
P = [dict(h, field=n, mode='fast', tref=r['tref'], dir=d, is_known=bool(h.get('known'))) for d in ('fwd', 'rev') for h in r['peaks'][d]]
C.run(int(n[1:5]), int(n[6]), int(n[8]), P)
for p in json.load(open(C.OUT / f'{n}.json'))['peaks']: print(p['dir'], f"z {p['z']:.1f} ({p['x']:.0f}, {p['y']:.0f}) {p['speed']:.1f} px/day known {p['is_known']} dose {p['dose0']:.2f} (z gained about {1.3 * p['dose0']:.1f}); same path moved by 100, -100, 200, -200 px:", [round(p[f'dose{s}'], 2) for s in (100, -100, 200, -200)], 'top', p['top'][:3])
