#!/usr/bin/env python3
"""Writes SURVEY-B.md: text from tools/b/report_text.md, tables from the result files."""
import csv, json, subprocess, sys, os, re, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; P = R / 'results/part-b'; own = [f"s{int(r['sector']):04}_{r['cam']}_{r['ccd']}" for r in csv.DictReader(open(R / 'CLAIMS-B.csv'))]; done = [f for f in own if (P / f'{f}.json').exists()]
sys.path[:0] = [str(R)]
def area(f):
    from search import known
    s, c, k = f[1:].split('_'); w = known.wcs_of(known.field(int(s), int(c), int(k))); g = np.linspace(0, 2047, 33); X, Y = np.meshgrid(g, g); ra, de = w.all_pix2world(X.ravel(), Y.ravel(), 0); u = np.stack([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))], 1).reshape(33, 33, 3)
    return float((np.linalg.norm(np.cross(u[1:, :-1] - u[:-1, :-1], u[:-1, 1:] - u[:-1, :-1]), axis=2)).sum() * (180 / np.pi) ** 2)
A = {f: area(f) for f in done}; notes = list(csv.DictReader(open(R / 'tools/b/notes.csv'))); T = {m: {n: {} for n in ('fwd', 'rev')} for m in ('fast', 'slow')}; rows = []; U = []; nk = {'fast': 0, 'slow': 0}
for f in done:
    r = [f, f'{A[f]:.0f}']
    for m in T:
        x = '' if m == 'fast' else '_slow'; d = json.load(open(P / f'{f}{x}.json')); kj = P / f'{f}{x}_known.json'; K = json.load(open(kj)) if kj.exists() else {}
        for n in T[m]:
            for k, v in d['count'][n].items(): T[m][n][k] = T[m][n].get(k, 0) + v
        r += [' / '.join(f"{d['count']['fwd'][k]}:{d['count']['rev'][k]}" for k in ('6.5', '7', '7.5')), ' '.join(f'{v:.0f}' for v in d['depth']['sn'])]
        if m == 'fast': sec = sum(d['seconds'].values())
        else: r.append(f"{(sec + sum(d['seconds'].values())) / 60:.0f}")
        for h in d['peaks']['fwd']:
            if not (h['good'] and h['z'] >= 7.5): continue
            c = [c for c in K.get('fwd', []) if abs(c['x'] - h['x']) < .6 and abs(c['y'] - h['y']) < .6]; M = [o for o in (c[0]['objects'] if c else []) if o['cls'] in ('MATCH', 'NEAR')] or (h.get('known') if not c else [])
            if M: nk[m] += 1; continue
            t = next((q['note'] for q in notes if (q['field'], q['mode'], q['dir']) == (f, m, 'fwd') and abs(float(q['x']) - h['x']) < 1.5), 'not looked at'); ra, de = (c[0]['track']['ra'][4], c[0]['track']['dec'][4]) if c else (None, None)
            U.append((t.startswith('artefact'), -h['z'], f"| {f} | {m} | {h['z']:.1f} | {h['x']:.1f}, {h['y']:.1f} | {h['vx']:.2f}, {h['vy']:.2f} | {h.get('vet', {}).get('V', float('nan')):.1f} | {f'{ra:.4f} {de:+.4f}' if ra else '-'} | {t} |"))
    rows.append('| ' + ' | '.join(r) + ' |')
U.sort(); good = [u[2] for u in U if not u[0]]; bad = [u for u in U if u[0]]; ks = ('6.5', '6.75', '7', '7.25', '7.5', '7.75', '8', '9')
tab = {'NFIELDS': str(len(done)), 'AREA': f'{sum(A.values()):,.0f}', 'NOTDONE': ', '.join(f for f in own if f not in done) or 'none',
 'COUNTS': '| Range | Direction | ' + ' | '.join(ks) + ' |\n|---|---|' + '---|' * len(ks) + '\n' + '\n'.join(f"| {dict(fast='6 to 18 px/day', slow='1 to 6 px/day')[m]} | {dict(fwd='forward', rev='reversed')[n]} | " + ' | '.join(str(T[m][n].get(k, 0)) for k in ks) + ' |' for m in T for n in T[m]),
 'FIELDS': '| Field | sq deg | 6 to 18 px/day, forward:reversed at z 6.5 / 7 / 7.5 | Depth | 1 to 6 px/day | Depth | min |\n|---|---|---|---|---|---|---|\n' + '\n'.join(rows),
 'NKNOWN': f"{nk['fast']} in the fast range and {nk['slow']} in the slow range", 'NOPEN': str(len(good)), 'NART': str(len(bad)), 'KNOWN': subprocess.run([sys.executable, str(R / 'tools/b/stats.py')], capture_output=True, text=True).stdout and '\n'.join(l.strip() for l in subprocess.run([sys.executable, str(R / 'tools/b/stats.py')], capture_output=True, text=True).stdout.splitlines() if False),
 'PEAKS': '| Field | Range | z | x, y | vx, vy | V | RA, Dec mid-sector | State |\n|---|---|---|---|---|---|---|---|\n' + '\n'.join(good)}
K = {}
for f in done:
    for m in T:
        d = json.load(open(P / f'{f}{"" if m == "fast" else "_slow"}.json'))
        for o in {q['name']: q for q in d['known_in_range']}.values():
            if o['r'] > 4.5 and o['on_chip'][1] - o['on_chip'][0] > 17.5: K.setdefault((m, min(max(int(o['V'] * 2) / 2, 20), 22)), []).append(float(o['z'] or 0) >= 7.5)
tab['KNOWN'] = '| V | 6 to 18 px/day | 1 to 6 px/day |\n|---|---|---|\n' + '\n'.join(f"| {'under 20.5' if v == 20 else f'{v} to {v + .5}'} | " + ' | '.join(f"{sum(K.get((m, v), []))} of {len(K.get((m, v), []))}" for m in T) + ' |' for v in (20, 20.5, 21, 21.5, 22))
s = open(R / 'tools/b/report_text.md').read()
for k, v in tab.items(): s = s.replace('{{' + k + '}}', v)
open(R / 'SURVEY-B.md', 'w').write(s); print(re.findall(r'\{\{\w+\}\}', s), len(s.split()), 'words', len(good), 'open', len(bad), 'artefacts')
