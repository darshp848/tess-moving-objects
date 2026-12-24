"""Rebuild STATUS-H.md and results/part-a/peaks_h.csv from the result files of the fields worker H has claimed.
  python tools/h/status.py     Hand-written notes come from tools/h/notes.md (top) and tools/h/verdicts.json (one line per peak)."""
import csv, json, math, re
from datetime import datetime, timezone
from pathlib import Path
R = Path(__file__).resolve().parents[2]; H = R / 'tools/h'; O = R / 'results/part-a'
fields = [tuple(map(int, l.split(',')[:3])) for l in (R / 'CLAIMS-H.csv').read_text().splitlines()[1:]]
V = json.loads((H / 'verdicts.json').read_text()) if (H / 'verdicts.json').exists() else {}
T = ('6.5', '7', '7.5', '8'); tot = {m: dict(fwd=dict.fromkeys(T, 0), rev=dict.fromkeys(T, 0), n=0) for m in ('fast', 'slow')}; rows = []; peaks = []; known = []; wait = []
for k in fields:
    n = 's{:04}_{}_{}'.format(*k); c = []; tm = 0
    for m, suf in (('fast', ''), ('slow', '_slow')):
        f = O / f'{n}{suf}.json'
        if not f.exists(): f = R / 'results/part-epoch2' / f.name
        if not f.exists(): c += ['-', '-']; continue
        r = json.load(open(f)); tot[m]['n'] += 1; tm += sum(r['seconds'].values()) / 60
        for s in ('fwd', 'rev'):
            for t in T: tot[m][s][t] += r['count'][s][t]
        c += [' / '.join(f"{r['count']['fwd'][t]}:{r['count']['rev'][t]}" for t in T[:3]) + (' noisy' if r['noisy'] else ''), ' '.join('-' if not isinstance(x, (int, float)) or math.isnan(x) else f'{x:.0f}' for x in r['depth'].get('sn') or [])]
        known += [(n, m, o) for o in r['known_in_range']]
        for s in ('fwd', 'rev'):
            i = 0
            for h in r['peaks'][s]:
                if h['good'] and h['z'] >= 7.5:
                    i += 1; q = h.get('vet', {}); key = f'{n}_{m}_{s}{i}'; kn = '; '.join(o['name'] for o in h.get('known', []))
                    peaks.append(dict(key=key, sector=k[0], cam=k[1], ccd=k[2], mode=m, dir=s, z=round(h['z'], 2), x=round(h['x'], 1), y=round(h['y'], 1), vx=round(h['vx'], 2), vy=round(h['vy'], 2), rate=round(math.hypot(h['vx'], h['vy']), 2), delta=round(h['delta'], 1), btjd=round(r['tref'], 3), V=round(q.get('V', 0), 1), shape=round(q.get('shape', -1), 2), chi=round(h['chi'], 1), known=kn, note=V.get(key, '')))
    if '-' in c: wait.append(n)
    rows.append(f'| {n} | ' + ' | '.join(c) + f' | {tm:.0f} |')
if peaks:
    with open(O / 'peaks_h.csv', 'w', newline='') as f: w = csv.DictWriter(f, peaks[0]); w.writeheader(); w.writerows(peaks)
L = ['# STATUS, survey worker H', f'{datetime.now(timezone.utc):%H:%M} UTC, 24 Dec 2026.', '', (H / 'notes.md').read_text().strip() if (H / 'notes.md').exists() else '', '', '## Fields',
     'Counts are forward:reversed after cuts at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.', '', '| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth | Minutes |', '|---|---|---|---|---|---|', *rows, '']
for m, t in (('fast', '6 to 18'), ('slow', '1 to 6')): L.append(f"Total {t} px/day, {tot[m]['n']} fields, forward:reversed: " + ', '.join(f"{tot[m]['fwd'][a]}:{tot[m]['rev'][a]} at {a}" for a in T) + '.  ')
if wait: L += ['', 'Claimed, not finished: ' + ', '.join(wait) + '.']
hd = ['| Peak | x, y | vx, vy | delta | z | V | shape | Note |', '|---|---|---|---|---|---|---|---|']
def tab(P): return [f"| {p['key']} | {p['x']}, {p['y']} | {p['vx']}, {p['vy']} | {p['delta']} | {p['z']} | {p['V']} | {p['shape']} | {p['known'] or p['note']} |" for p in P]
L += ['', '## Forward peaks, z >= 7.5, no known object found by `search/known.py`', "The full known-object check belongs to session K. V is the value printed by the vetting step.", '', *hd, *tab(sorted((p for p in peaks if p['dir'] == 'fwd' and not p['known']), key=lambda p: -p['z'])), '', '## Forward peaks that match a known object', '', *hd, *tab([p for p in peaks if p['dir'] == 'fwd' and p['known']]), '', '## Reversed peaks, z >= 7.5', '', *hd, *tab([p for p in peaks if p['dir'] == 'rev'])]
on = [(n, m, o) for n, m, o in known if o['on_chip'][1] - o['on_chip'][0] > 20 and o['r'] > 4]
L += ['', '## Known objects in the speed range, V < 22.5, farther than 4 au from the Sun, on the CCD for more than 20 days', '', '| V | in range | found (any z >= 6) | found z >= 7.5 |', '|---|---|---|---|']
for a, b in ((0, 20), (20, 21), (21, 21.5), (21.5, 22), (22, 22.5)):
    q = [o for *_, o in on if a <= o['V'] < b]; L.append(f"| {a} to {b} | {len(q)} | {sum(o['z'] is not None for o in q)} | {sum((o['z'] or 0) >= 7.5 for o in q)} |")
mb = [f"{n} {m} {o['name']} V {o['V']:.1f}" for n, m, o in on if o['z'] is None and o['V'] < 21.5]
if mb: L += ['', 'Brighter than V 21.5 and not found: ' + '; '.join(mb) + '.']
(R / 'STATUS-H.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L[-60:]))
