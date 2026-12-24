"""Print the tables of STATUS-J.md from the result files of the fields in CLAIMS-J.csv."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[2]; F = []; P = []; tot = {}; notes = {}
f = R / 'tools/j/vet.json'; notes = json.load(open(f)) if f.exists() else {}
import csv, io, subprocess
kk = subprocess.run(['git', '-C', str(R), 'show', 'origin/known-desk:KNOWN.csv'], capture_output=True, text=True).stdout
K_ = list(csv.DictReader(io.StringIO(kk)))
def desk(n, m, h):
    for o in K_:
        if o['field'] == n and o['range'] == m and abs(float(o['x']) - h['x']) < 3 and abs(float(o['y']) - h['y']) < 3:
            return (f"{o['how_sure']}" + (f" {o['best_match']}, {o['distance_px']} px" if o['best_match'] else '') + (f" ({o['note']})" if o['note'] else '')).replace('|', '/')
    return 'not yet'
for l in (R / 'CLAIMS-J.csv').read_text().splitlines()[1:]:
    s, c, d, p, t = l.split(','); n = f's{int(s):04}_{c}_{d}'; row = f'| {n[1:]} |'
    for m in ('fast', 'slow'):
        q = R / f'results/part-{p.lower()}' / (n + ('' if m == 'fast' else '_slow') + '.json')
        if not q.exists(): row += ' not done | | |'; continue
        r = json.load(open(q)); C = r['count']; T = tot.setdefault(m, [0, 0, 0, 0, 0, 0, 0])
        for i, z in enumerate(('6.5', '7', '7.5')): T[2 * i] += C['fwd'][z]; T[2 * i + 1] += C['rev'][z]
        T[6] += 1; g = lambda z: f"{C['fwd'][z]}/{C['rev'][z]}"
        kn = '; '.join(f"{o['name']} V {o['V']:.1f} " + (f"z {o['z']:.1f}" if o['z'] else 'not found') for o in r['known_in_range'] if o['V'] < 22 or (o['z'] or 0) >= 7)
        row += f" {g('6.5')}, {g('7')}, **{g('7.5')}**{' noisy' if r['noisy'] else ''} | {kn or 'none'} | {r['depth']['sn'][2]:.0f} |"
        for k in ('fwd', 'rev'):
            for h in r['peaks'][k]:
                if h['good'] and h['z'] >= 7.5:
                    K = '; '.join(f"{o['name']} V {o['V']:.1f}, {o['sep']} px" for o in h.get('known', [])); v = h.get('vet', {}); key = f"{n[1:]} {m} {k} {h['x']:.0f} {h['y']:.0f}"
                    P.append((bool(K), k, f"| {n[1:]} | {m} | {k} | {h['x']:.1f} | {h['y']:.1f} | {r['tref']:.2f} | {h['vx']:.2f} | {h['vy']:.2f} | {h['delta']:.1f} | {h['z']:.1f} | {v.get('V', 0):.1f} | {v.get('shape', 0):.2f} | {K or '-'} | {desk(n, m, h) if k == 'fwd' else '-'} | {notes.get(key, '')} |"))
    F.append(row)
print('## Fields\nCounts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: V < 22, or found at z 7 or more.\n')
print('| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |\n|---|---|---|---|---|---|---|'); print('\n'.join(F))
for m, T in tot.items(): print(f'\nTotal {m}, {T[6]} fields, forward/reversed: z 6.5 {T[0]}/{T[1]}, z 7.0 {T[2]}/{T[3]}, z 7.5 {T[4]}/{T[5]}.')
H = '| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |\n|' + '---|' * 15
print('\n## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks\n'); print(H); print('\n'.join(p[2] for p in P if not p[0]))
print('\n## Peaks at z >= 7.5 matched to a known object by `search/known.py`\n'); print(H); print('\n'.join(p[2] for p in P if p[0]))
