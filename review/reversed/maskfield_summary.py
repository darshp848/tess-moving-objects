"""Counts of maskfield.py, and (post hoc, not in the rule) the same counts without peaks that lie on the trail of an
asteroid brighter than V 15 (peak position at mid-sector within 40 px of any place the asteroid has during the sector).

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python review/reversed/maskfield_summary.py SECTOR CAM CCD
"""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import asteroids as A
sec, cam, ccd = map(int, sys.argv[1:4]); name = f's{sec:04}_{cam}_{ccd}'; r = json.load(open(f'/home/user/work-r/reversed/mask/{name}.json'))
O = A.objects(sec, cam, ccd); j = [o['j'] for o in O['obj'] if o['V'] < 15 and o['rate'] > 18.5]; X, Y = O['X'][:, j], O['Y'][:, j]
# fine sampling of the trails
tx = np.concatenate([np.interp(np.linspace(0, len(X) - 1, 40 * len(X)), np.arange(len(X)), X[:, k]) for k in range(len(j))]); ty = np.concatenate([np.interp(np.linspace(0, len(Y) - 1, 40 * len(Y)), np.arange(len(Y)), Y[:, k]) for k in range(len(j))])
g = np.isfinite(tx) & np.isfinite(ty); tx, ty = tx[g], ty[g]
print(name, 'asteroids brighter than V 15:', len(j), [(o['name'], round(o['V'], 1)) for o in O['obj'] if o['V'] < 15 and o['rate'] > 18.5])
def near(p): return bool((np.hypot(tx - p['x'], ty - p['y']) < 40).any())
out = {}
for k, v in r.items():
    row = {}
    for n in ('fwd', 'rev'):
        P = [p for p in v[n]['peaks'] if p['good'] and not p['known']]; sp = np.array([np.hypot(p['vx'], p['vy']) for p in P]); z = np.array([p['z'] for p in P]); nb = np.array([near(p) for p in P], bool)
        for t in (6.5, 7.5):
            row[f'{n} z>={t}'] = dict(below14=int(((z >= t) & (sp < 14)).sum()), from14=int(((z >= t) & (sp >= 14)).sum()), below14_off_trails=int(((z >= t) & (sp < 14) & ~nb).sum()), from14_off_trails=int(((z >= t) & (sp >= 14) & ~nb).sum()))
    out[k] = row; print(k, v.get('order', ''))
    for q, w in row.items(): print('   ', q, w)
    if 'known' in v['fwd']: print('    known:', [(q['name'], q['z'], q['z0loc']) for q in v['fwd']['known']], '| strongest unnamed:', max([(p['z'], p['x'], p['y']) for p in v['fwd']['peaks'] if p['good'] and not p['known']], default=None))
json.dump(dict(field=name, counts=out, mask=r.get('after', {}).get('mask'), full=r), open(Path(__file__).resolve().parent / f'maskfield_{name}.json', 'w'), default=float)
