"""Writes the tables of SURVEY-D.md: fields, pooled counts, known objects found and missed, unexplained peaks."""
import json, csv, re, sys
from pathlib import Path
sys.path.insert(0, '/home/user/run'); from search import cuts
P = Path('/home/user/tess-moving-objects/results/part-d'); EPOCH2 = {'s0046_1_4'}
F, tot, N, note = [], {}, {}, json.load(open(P/'notes.json')); K = {}
fields = sorted({f.stem.replace('_slow', '') for f in P.glob('s????_?_?*.json') if 'known' not in f.stem})
out = ['| Field | Fast fwd / rev at 6.5 | at 7 | at 7.5 | Slow fwd / rev at 6.5 | at 7 | at 7.5 | S/N of V 20.5 at 6-10, 10-14, 14-18 px/day | slow, 1-2.7, 2.7-4.3, 4.3-6 |', '|---|---|---|---|---|---|---|---|---|']
for n in fields:
    row = [n.replace('s00', 'S').replace('_1_', ' 1-')+(' (second epoch)' if n in EPOCH2 else '')]; dep = []
    for m, s in (('fast', ''), ('slow', '_slow')):
        r = json.load(open(P/f'{n}{s}.json')); c = {}
        for d in ('fwd', 'rev'):
            for h in r['peaks'][d]: h['good'] = bool(cuts.good(h, mode=m))
            c[d] = [sum(h['good'] and h['z'] >= t for h in r['peaks'][d]) for t in (6.5, 7, 7.5, 8)]
            if n not in EPOCH2: a = tot.setdefault((m, d), [0]*4); a[:] = [x+y for x, y in zip(a, c[d])]
        row += [f"{c['fwd'][k]} / {c['rev'][k]}" for k in range(3)]; dep.append(', '.join(f'{b[2]:.0f}' for b in r['depth'].get('by_rate', [])))
        z = {q['name']: 0 for q in r['known_in_range']}
        for h in r['peaks']['fwd']:
            if h['good'] and h['z'] >= 6.5:
                for q in h.get('known', []): z[q['name']] = max(z.get(q['name'], 0), h['z'])
        span = max(q['on_chip'][1] for q in r['known_in_range'])-min(q['on_chip'][0] for q in r['known_in_range']) if r['known_in_range'] else 1
        for q in r['known_in_range']:
            if q['r'] > 4.5 and q['on_chip'][1]-q['on_chip'][0] > 15 and 0 <= q['x'] < 2048 and 0 <= q['y'] < 2048 and q['V'] < 22.5: K[(n, m, q['name'])] = (q['V'], q['rate'], z.get(q['name'], 0))
    out.append('| '+' | '.join(row+dep)+' |')
print('\n'.join(out)); print('\nTotals without second-epoch fields (z >= 6.5 / 7 / 7.5 / 8):'); [print(f'- {k[0]} {k[1]}:', ' / '.join(map(str, v))) for k, v in tot.items()]
print('\nfields', len(fields), 'area sq deg about', round((len(fields)-len(EPOCH2))*(2048*21/3600)**2))
for m in ('fast', 'slow'):
    print('\nKnown objects beyond 4.5 au,', m, ': bin, on CCD, found z>=7.5, found z>=6.5')
    for a, b in ((0, 20.5), (20.5, 21), (21, 21.5), (21.5, 22), (22, 22.5)):
        v = [x for k, x in K.items() if k[1] == m and a <= x[0] < b]; print(f'| V {a} to {b} | {len(v)} | {sum(x[2] >= 7.5 for x in v)} | {sum(x[2] >= 6.5 for x in v)} |')
    print('  missed brighter than V 21.5:', [(k[0], k[2], x) for k, x in K.items() if k[1] == m and x[0] < 21.5 and x[2] < 6.5])
print()
