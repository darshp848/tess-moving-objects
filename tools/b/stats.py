#!/usr/bin/env python3
"""Numbers for SURVEY-B.md: counts, depth, known objects found against magnitude (own fields only: CLAIMS-B.csv)."""
import json, csv, re, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; P = R / 'results/part-b'
F = [f"s{int(r['sector']):04}_{r['cam']}_{r['ccd']}" for r in csv.DictReader(open(R / 'CLAIMS-B.csv'))]; F = [f for f in F if (P / f'{f}.json').exists()]; print(len(F), 'fields')
notes = [r for r in csv.DictReader(open(R / 'tools/b/notes.csv'))]
for m in ('fast', 'slow'):
    T = {n: {} for n in ('fwd', 'rev')}; known = unk = 0; K = {}; D = []
    for f in F:
        d = json.load(open(P / f'{f}{"" if m == "fast" else "_slow"}.json')); D.append(d['depth']['sn'])
        kj = P / f'{f}{"" if m == "fast" else "_slow"}_known.json'; kk = json.load(open(kj)) if kj.exists() else {'fwd': []}
        for n in T:
            for k, v in d['count'][n].items(): T[n][k] = T[n].get(k, 0) + v
        for h in d['peaks']['fwd']:
            if h['good'] and h['z'] >= 7.5:
                c = [c for c in kk['fwd'] if abs(c['x'] - h['x']) < .6 and abs(c['y'] - h['y']) < .6]; M = c and any(o['cls'] in ('MATCH', 'NEAR') for o in c[0]['objects']); known += bool(M); unk += not M
        for o in {q['name']: q for q in d['known_in_range']}.values():
            on = (o['on_chip'][1] - o['on_chip'][0]) / 25; K.setdefault(min(int(o['V'] * 2) / 2, 23), []).append((float(o['z'] or 0) >= 7.5, on > .7))
    print(m, 'fwd', T['fwd'], '\n     rev', T['rev'], '\n     fwd z>=7.5: known', known, 'not matched', unk, 'median depth S/N at V 20.5', np.median(D, 0).round(1))
    for v in sorted(K): a = [x for x, on in K[v] if on]; print(f'     V {v:.1f} to {v + .5:.1f}: found {sum(a)} of {len(a)} known (on the chip over 70% of the time)')
