#!/usr/bin/env python3
"""Tables from results/part-b: fields with counts, peaks at z >= 7.5, known objects found and missed. Prints Markdown."""
import json, sys, csv, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; P = R / 'results' / (sys.argv[1] if len(sys.argv) > 1 else 'part-b')
notes = {}
for r in csv.DictReader(open(R / 'tools/b/notes.csv')) if (R / 'tools/b/notes.csv').exists() else []: notes[r['field'], r['mode'], r['dir'], float(r['x'])] = r['note']
F = []; PK = []; KN = []; tot = {m: {n: {k: 0 for k in ('6.5', '7', '7.5', '8')} for n in ('fwd', 'rev')} for m in ('fast', 'slow')}
def cls(name, mode, n, h):
    f = P / f'{name}{"" if mode == "fast" else "_slow"}_known.json'
    if f.exists():
        for c in json.load(open(f)).get(n, []):
            if abs(c['x'] - h['x']) < .6 and abs(c['y'] - h['y']) < .6:
                o = [f"{q['cls']} {q['name']} V {q['V']}" for q in c['objects']] + [f"ITF {q['tracklet']}" for q in c['itf'] or []]
                return '; '.join(o[:3]) or 'nothing known', c['track']['ra'][4], c['track']['dec'][4]
    k = h.get('known') or []; return ('; '.join(f"{q['name']} V {q['V']}" for q in k[:2]) or 'not checked yet'), None, None
for f in sorted(P.glob('s????_?_?.json')):
    row = [f.stem]
    for mode, g in (('fast', f), ('slow', f.with_name(f.stem + '_slow.json'))):
        if not g.exists(): row += ['-'] * 2; continue
        d = json.load(open(g)); c = d['count']
        for n in ('fwd', 'rev'):
            for k in tot[mode][n]: tot[mode][n][k] += c[n].get(k, 0)
        row.append(' / '.join(f"{c['fwd'][k]}:{c['rev'][k]}" for k in ('6.5', '7', '7.5')) + (' noisy' if d['noisy'] else ''))
        s = d['depth'].get('sn'); row.append(' '.join(f'{v:.0f}' for v in s) if s else '-')
        for n in ('fwd', 'rev'):
            for h in d['peaks'][n]:
                if h.get('good') and h['z'] >= 7.5:
                    w, ra, dec = cls(f.stem, mode, n, h); PK.append((f.stem, mode, n, h, w, ra, dec))
        for o in {q['name']: q for q in d['known_in_range']}.values(): KN.append((f.stem, mode, o))
    F.append(row)
print(f'{len(F)} fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.\n')
print('| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |\n|---|---|---|---|---|'); [print('| ' + ' | '.join(r) + ' |') for r in F]
print('\nTotals, forward:reversed. ' + ' '.join(f"{ {'fast': '6 to 18 px/day', 'slow': '1 to 6 px/day'}[m]}: " + ', '.join(f"{tot[m]['fwd'][k]}:{tot[m]['rev'][k]} at {k}" for k in tot[m]['fwd']) + '.' for m in tot))
print('\n### Peaks at z 7.5 or more, after cuts\n| Field | Range | Direction | z | x | y | vx | vy | delta | V | RA, Dec mid-sector | Known-object check | Note |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for a, m, n, h, w, ra, dec in PK:
    v = h.get('vet') or {}; print(f"| {a} | {m} | {n} | {h['z']:.1f} | {h['x']:.1f} | {h['y']:.1f} | {h['vx']:.2f} | {h['vy']:.2f} | {h['delta']:.1f} | {v.get('V', float('nan')):.1f} | {f'{ra:.4f} {dec:+.4f}' if ra else '-'} | {w} | {next((t for (f, g, i, x), t in notes.items() if (f, g, i) == (a, m, n) and abs(x - h['x']) < 1.5), '')} |")
print('\n### Known objects in the speed range on the CCD\n| Field | Range | Object | V | px/day | r (au) | z found |\n|---|---|---|---|---|---|---|')
for a, m, o in sorted(KN, key=lambda q: q[2]['V']): print(f"| {a} | {m} | {o['name']} | {o['V']:.1f} | {o['rate']:.1f} | {o['r']:.1f} | {'%.1f' % float(o['z']) if o['z'] else 'no'} |")
