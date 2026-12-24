"""Worker N: write STATUS-N.md from the result files, NOTES-N.md and CLAIMS-N.csv.  python tools/n/status.py ["line about now"]"""
import csv, datetime as dt, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; D = R / 'results' / 'part-c'; NOTES = json.loads((R / 'tools/n/notes.json').read_text()) if (R / 'tools/n/notes.json').exists() else {}
C = [tuple(map(int, r[:3])) for r in list(csv.reader(open(R / 'CLAIMS-N.csv')))[1:]] if (R / 'CLAIMS-N.csv').exists() else []
S = {}; rows = []; pk = []; done = 0
for k in C:
    for m in ('fast', 'slow'):
        E = next((q for q in (D, D.parent / 'part-b', D.parent / 'part-a', D.parent / 'part-epoch2') if (q / f's{k[0]:04}_{k[1]}_{k[2]}.json').exists()), D); f = E / (f's{k[0]:04}_{k[1]}_{k[2]}' + ('' if m == 'fast' else '_slow') + '.json')
        if not f.exists(): continue
        r = json.loads(f.read_text()); c = r['count']; done += m == 'slow'
        t = lambda n: ' / '.join(str(c[n][z]) for z in ('6.5', '7', '7.5'))
        sn = r['depth'].get('sn') or []; on = [o for o in r['known_in_range'] if o['on_chip'][1] - o['on_chip'][0] > 14]
        rows.append(f"| S{k[0]} {k[1]}-{k[2]} | {m} | {t('fwd')} | {t('rev')} | {' '.join(f'{x:.0f}' for x in sn)} | {sum(o['z'] is not None and o['z'] >= 7.5 for o in on if o['V'] < 21.5)} of {sum(o['V'] < 21.5 for o in on)} | {round(sum(r['seconds'].values()) / 60, 1)} | {'noisy' if r['noisy'] else ''} |")
        q = S.setdefault(m, dict(n=0, fwd=[0] * 4, rev=[0] * 4)); q['n'] += 1
        for n in ('fwd', 'rev'):
            for i, z in enumerate(('6.5', '7', '7.5', '8')): q[n][i] += c[n][z]
        for n in ('fwd', 'rev'):
            for h in r['peaks'][n]:
                if h['good'] and h['z'] >= 7.5:
                    key = f"s{k[0]:04}_{k[1]}_{k[2]}_{m}_{n}_{h['x']:.0f}_{h['y']:.0f}"; kn = ', '.join(f"{q['name']}" + (f" V {q['V']:.1f}" if 'V' in q else '') for q in h.get('known', [])) or '-'
                    pk.append(f"| S{k[0]} {k[1]}-{k[2]} | {m} | {n} | {h['x']:.1f}, {h['y']:.1f} | {r['tref']:.2f} | {h['vx']:.2f}, {h['vy']:.2f} | {h['delta']:.1f} | {h['z']:.1f} | {h.get('vet', {}).get('V', 0):.1f} | {h.get('vet', {}).get('shape', 0):.2f} | {kn} | {NOTES.get(key, '')} |")
now = dt.datetime.now(dt.timezone.utc); head = (R / 'NOTES-N.md').read_text() if (R / 'NOTES-N.md').exists() else ''
o = [f'# STATUS, survey worker N (24 Dec 2026)', '', f'Updated {now:%H:%M} UTC. {done} fields finished. ' + (' '.join(sys.argv[1:])), '', head.strip(), '', '## Fields',
     'Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast. "Known" counts listed objects brighter than V 21.5 that are on the CCD for more than 14 days, and how many came out at z >= 7.5.', '',
     '| Field | Range | Forward | Reversed | Depth | Known found | Minutes | Flag |', '|---|---|---|---|---|---|---|---|', *rows, '']
for m, q in S.items(): o.append(f"- Sum, {m}, {q['n']} fields, at 6.5 / 7 / 7.5 / 8: forward {' / '.join(map(str, q['fwd']))}, reversed {' / '.join(map(str, q['rev']))}")
o += ['', '## Peaks at z >= 7.5', 'One sector each: these are peaks. "Known" is the pipeline\'s own list (`search/known.py`); the full check belongs to session K (`KNOWN.csv` on `known-desk`). V assumes V - T = 0.65.', '',
      '| Field | Range | Direction | x, y | BTJD | vx, vy | delta au | z | V | shape | Known | Note |', '|---|---|---|---|---|---|---|---|---|---|---|---|', *pk, '']
(R / 'STATUS-N.md').write_text('\n'.join(o))
print('\n'.join(rows[-2:]))
