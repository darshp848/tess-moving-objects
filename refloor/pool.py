"""All planted objects of this session together: what the lower floor adds, by the measured S/N, and the real lists. python refloor/pool.py"""
import json, glob, numpy as np
A = []; new = dict(fwd=[], rev=[]); tot = {k: dict(fwd=0, rev=0) for k in ('6.0', '5.0')}; t75 = {k: dict(fwd=0, rev=0) for k in ('6.0', '5.0')}; area = 0
for f in sorted(glob.glob('results/part-refloor/*_floor5.json')):
    d = json.load(open(f))
    if 'lists' not in d: continue
    area += d['tiles'] / 64
    A += [(o['z6'], o['z5'], o['frac']) for o in d.get('plant_list', [])]
    for n in ('fwd', 'rev'):
        for k in tot: tot[k][n] += d['lists'][k]['count'][n]['6.5']; t75[k][n] += d['lists'][k]['count'][n]['7.5']
        o = {(h['x'], h['y']) for h in d['lists']['6.0']['peaks'][n] if h['good']}; new[n] += [(d['name'], round(h['x']), round(h['y']), round(h['z'], 2), round(h['z0'], 2), round(sum(h['segd'])), [k['name'] for k in h.get('known') or []]) for h in d['lists']['5.0']['peaks'][n] if h['good'] and (h['x'], h['y']) not in o]
A = np.array(A); k = A[:, 2] > .6; z6, z5 = A[k, 0], A[k, 1]
print('area in CCDs', round(area, 2), 'peaks over 6.5', tot, 'over 7.5', t75)
print('planted', k.sum(), 'found over 6.5: floor 6.0', (z6 >= 6.5).sum(), 'floor 5.0', (z5 >= 6.5).sum(), '| over 7.5:', (z6 >= 7.5).sum(), (z5 >= 7.5).sum(), '| found only with 5.0, z:', np.round(np.sort(z5[(z5 >= 6.5) & (z6 < 6.5)]), 1).tolist(), '| z 6.5 to 7.5 in the 5.0 list:', ((z5 >= 6.5) & (z5 < 7.5)).sum(), 'of them in the 6.0 list', ((z5 >= 6.5) & (z5 < 7.5) & (z6 >= 6.5)).sum())
for n in new: print('new', n, new[n])
