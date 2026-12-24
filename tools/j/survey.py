"""Print the numbers of SURVEY-J.md: fields, area, counts, scaled 50% limits. Limit = limit of S22 1-4 (400 injections, final code)
+ 2.5 log10(depth of the field / depth of S22 1-4), by the median S/N of the V = 20.5 injections; it is a scaling, not a measurement."""
import json, math
from pathlib import Path
R = Path(__file__).resolve().parents[2]; REF = dict(fast=(22.03, 30.93), slow=(21.59, 24.34)); T = {}; rows = []
for l in (R / 'CLAIMS-J.csv').read_text().splitlines()[1:]:
    s, c, d, p, t = l.split(','); n = f's{int(s):04}_{c}_{d}'; grp = 'epoch2' if p == 'epoch2' else 'survey'; row = [f'S{s} {c}-{d}', p]
    for m in ('fast', 'slow'):
        q = R / f'results/part-{p.lower()}' / (n + ('' if m == 'fast' else '_slow') + '.json')
        if not q.exists(): row += ['not done', '']; continue
        r = json.load(open(q)); C = r['count']; dep = r['depth']['sn'][2]; lim = REF[m][0] + 2.5 * math.log10(dep / REF[m][1]); k = T.setdefault((grp, m), dict(n=0, noisy=0, lim=[], **{f'{a}{z}': 0 for a in ('fwd', 'rev') for z in ('6.5', '7', '7.5')}, known=0, un=0, found={}))
        k['n'] += 1; k['noisy'] += r['noisy']; k['lim'].append(lim)
        for a in ('fwd', 'rev'):
            for z in ('6.5', '7', '7.5'): k[a + z] += C[a][z]
        for h in r['peaks']['fwd']:
            if h['good'] and h['z'] >= 7.5: k['known' if h.get('known') else 'un'] += 1
        for o in r['known_in_range']:
            b = '< 21' if o['V'] < 21 else '21 to 21.5' if o['V'] < 21.5 else '21.5 to 22' if o['V'] < 22 else '22 to 22.5'
            on = o['on_chip'][1] - o['on_chip'][0] if o.get('on_chip') else 0
            f = k['found'].setdefault(b, [0, 0]); f[1] += 1; f[0] += bool(o['z'] and o['z'] >= 7.5)
        row += [f"{C['fwd']['7.5']}/{C['rev']['7.5']}" + (' noisy' if r['noisy'] else ''), f'{lim:.1f}']
    rows.append(row)
print('| Field | Part | Fast, forward/reversed at 7.5 | Fast, 50% limit V (scaled) | Slow, forward/reversed at 7.5 | Slow, 50% limit V (scaled) |\n|---|---|---|---|---|---|'); print('\n'.join('| ' + ' | '.join(r) + ' |' for r in rows)); print()
for (g, m), k in T.items():
    L = sorted(k['lim']); print(f"- **{'Survey fields' if g == 'survey' else 'Second-epoch fields'}, {m}: {k['n']} field{'s' if k['n'] > 1 else ''}**, forward/reversed z 6.5 {k['fwd6.5']}/{k['rev6.5']}, z 7 {k['fwd7']}/{k['rev7']}, z 7.5 {k['fwd7.5']}/{k['rev7.5']}; of the forward ones at 7.5, {k['known']} match `search/known.py` and {k['un']} do not. Noisy fields: {k['noisy']}. Scaled 50% limit V {L[0]:.1f} to {L[-1]:.1f}, median {L[len(L) // 2]:.1f}. Known objects found at 7.5 or more by V: " + ', '.join(f"{b}: {k['found'][b][0]} of {k['found'][b][1]}" for b in ('< 21', '21 to 21.5', '21.5 to 22', '22 to 22.5') if b in k['found']) + '.')
n = T[('survey', 'fast')]['n']; print(f'\nArea: {n} CCDs of about 134 sq deg = about {n * 134} sq deg of CCD-sectors ({n} survey fields; second-epoch fields not counted; overlaps between sectors not removed).')
