"""Second crossing pass, peaks at z >= 7.5 only: radius 3 px and the masked bright asteroids (V < 19) included.
For each peak: is there an asteroid brighter than V 19 within 3 px of the path for at least 0.03 day, and the dose of
the unmasked ones. Compared with the same path shifted by +-100 and +-200 px.   python review/reversed/cross3_summary.py"""
import json, glob, numpy as np
R = []
for f in sorted(glob.glob('/home/user/work-r/reversed/cross3/*.json')):
    d = json.load(open(f)); R += [dict(field=d['field'], **p) for p in d['peaks'] if not (p['dir'] == 'fwd' and p['is_known'])]
print(len(R), 'peaks')
for d in ('fwd', 'rev'):
    for nm, sel in (('all', lambda p: True), ('14 px/day and more', lambda p: p['speed'] >= 14), ('below 14', lambda p: p['speed'] < 14)):
        q = [p for p in R if p['dir'] == d and sel(p)]
        if not q: continue
        on = np.array([p['max0'] for p in q]); sh = np.array([[p[f'max{s}'] for s in (100, -100, 200, -200)] for p in q])
        print(f'{d} {nm}: n {len(q)} | strongest single crossing (any asteroid, 3 px): dose > 1 on path {int((on > 1).sum())}, expected from shifted {(sh > 1).mean() * len(q):.1f} | dose > 0.5: {int((on > .5).sum())}, expected {(sh > .5).mean() * len(q):.1f}')
for p in sorted(R, key=lambda p: (p['dir'], p['field'])): print(' ', p['dir'], p['field'], round(p['x']), round(p['y']), 'z', round(p['z'], 1), 'speed', round(p['speed'], 1), 'strongest', round(p['max0'], 2), 'shifted', [round(p[f'max{s}'], 2) for s in (100, -100, 200, -200)], p.get('top', [])[:2])
