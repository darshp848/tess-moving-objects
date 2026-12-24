"""Write SURVEY-M.md from the result files, CLAIMS-M.csv and the hand-written parts in tools/m/survey_head.md and survey_tail.md.  python tools/m/report.py"""
import csv, json, re, sys, numpy as np
from datetime import datetime, timezone
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'tools/m')); import run_part as rp
F = rp.fields(); mine = list(rp.rows((R / 'CLAIMS-M.csv').read_text())); O = R / 'results/part-b'; J = lambda p: json.load(open(p)) if p.exists() else None
REF = {'fast': (J(R / 'results/part-a/s0022_1_4.json'), [21.99, 22.06, 22.06], 22.03), 'slow': (J(R / 'results/part-a/s0022_1_4_slow.json'), [21.38, 21.79, 21.85], 21.59)}      # results/gates/injection_s0022_1_4_*.txt
NOTES = {tuple(r[:3]): (r[3], r[4]) for r in csv.reader(open(R / 'tools/m/peak_notes.csv'))} if (R / 'tools/m/peak_notes.csv').exists() else {}
PIX = 2048 ** 2 * (21 / 3600) ** 2; T = {m: {z: [0, 0] for z in ('6.5', '7', '7.5', '8', '9')} for m in REF}; rows = []; peaks = []; known = []; V50 = {m: [] for m in REF}; n = {m: 0 for m in REF}; miss = {m: [0, 0] for m in REF}; done = []; C = {}; NOORB = []; LOST = []; ARC = json.load(open(R / 'tools/m/arcs.json')) if (R / 'tools/m/arcs.json').exists() else {}


def v50(r, m):
    ref, v, _ = REF[m]; a = r['depth'].get('by_rate') or []; return [round(v[i] + 2.5 * np.log10(a[i][2] / ref['depth']['by_rate'][i][2]), 2) for i in range(min(3, len(a)))]


for k in mine:
    q = rp.nm(k)
    for m, s in (('fast', ''), ('slow', '_slow')):
        r = J(O / f'{q}{s}.json')
        if not r: continue
        n[m] += 1; done.append(k) if m == 'slow' else None; c = r['count']; v = v50(r, m); V50[m].append(v)
        for z in T[m]: T[m][z][0] += c['fwd'][z]; T[m][z][1] += c['rev'][z]
        g = [o for o in r['known_in_range'] if o['V'] < 22 and o['r'] > 4.5 and o['on_chip'][1] - o['on_chip'][0] > 18]; bad1 = [o for o in g if ARC.get(o['name'], [9])[0] == 1 and not (o['z'] or 0) >= 7.5]; g = [o for o in g if o not in bad1]; NOORB.extend(f"{q} {o['name']} V {o['V']:.1f} ({ARC[o['name']][1]})" for o in bad1); LOST.extend(f"{q} {m} {o['name']} V {o['V']:.1f}, z {o['z'] or 0:.1f}".replace('z 0.0', 'no peak') for o in g if not (o['z'] or 0) >= 7.5); f = [o for o in g if o['z'] is not None and o['z'] >= 7.5]; miss[m][0] += len(f); miss[m][1] += len(g)
        rows.append(f"| {q} | {F[k]['part'] if k in F else '-'} | {m} | {F[k]['ecl_lat'] if k in F else ''} | " + ' | '.join(f"{c['fwd'][z]}:{c['rev'][z]}" for z in ('6.5', '7', '7.5', '8')) + f" | {' / '.join(f'{x:.1f}' for x in v)} | {len(f)} of {len(g)} | {'yes' if r['noisy'] else 'no'} |")
        for d in ('fwd', 'rev'):
            for h in r['peaks'][d]:
                if not h['good'] or h['z'] < 7.5: continue
                w = h.get('vet', {}); kn = ', '.join(o['name'] for o in h.get('known', [])).replace('|', '\\|'); L = f"| {q} | {m} | {h['x']:.1f}, {h['y']:.1f} | {r['tref']:.3f} | {h['vx']:.2f}, {h['vy']:.2f} | {np.hypot(h['vx'], h['vy']):.1f} | {h['delta']:.1f} | {h['z']:.1f} | {w.get('V', np.nan):.1f} | {w.get('shape', np.nan):.2f} |"
                key = (q, m if d == 'fwd' else m + '-rev', f"{h['x']:.0f}"); note, cl = NOTES.get(key, ('', 'open' if d == 'fwd' else '')); C[cl] = C.get(cl, 0) + (d == 'fwd' and not (kn and not note)); (known if kn and not note else peaks).append((d, h['z'], L + (f' {kn} |' if kn and not note else f' {note} |')))
HEAD = '| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape |'; SEP = '|---|---|---|---|---|---|---|---|---|---|---|'
S = [(R / 'tools/m/survey_head.md').read_text().strip().replace('{NOW}', f'{datetime.now(timezone.utc):%H:%M}').replace('{NFIELDS}', str(len(done))).replace('{AREA}', f'{len(done) * PIX:.0f}').replace('{UNKNOWN}', str(sum(p[0] == 'fwd' for p in peaks))).replace('{KN}', str(C.get('known', 0))).replace('{DROP}', str(C.get('drop', 0))).replace('{OPEN}', str(C.get('open', 0))).replace('{PAIRS}', (R / 'tools/m/pairs.md').read_text().strip() + '\n\n' + (R / 'tools/m/ground.md').read_text().strip()), '', '## Fields done', '',
     f'{len(done)} CCD-sectors, {PIX:.0f} square degrees each, {len(done) * PIX:.0f} in all (sky seen twice counts twice). Counts are forward:reversed after cuts. "50% limit" is the V magnitude at which half of the planted objects are found, for three speed groups (6 to 10, 10 to 14, 14 to 18 px/day; slow: 1 to 2.7, 2.7 to 4.3, 4.3 to 6). It is the full blind test of Sector 22 camera 1 CCD 4 scaled with the depth measured in each field, not a full test in each field. "Known" counts catalogued objects brighter than V 22 and farther than 4.5 au from the Sun that are on the CCD for more than 18 days: found at z of 7.5 or more, of all. Objects seen on one opposition only are left out unless found, because their computed places are not good enough.', '',
     '| Field | Part | Range | Ecl. lat. | 6.5 | 7 | 7.5 | 8 | 50% limit, V | Known | Noisy |', '|---|---|---|---|---|---|---|---|---|---|---|', *rows, '']
for m, t in T.items():
    if n[m]:
        a = [v for v in V50[m] if len(v) == 3]; S += [f"**{'6 to 18' if m == 'fast' else '1 to 6'} px/day, {n[m]} fields:** " + ', '.join(f'{x}:{y} at {z}' for z, (x, y) in t.items()) + f". Median 50% limits {' / '.join(f'{x:.2f}' for x in np.median(a, 0))}. Known objects found {miss[m][0]} of {miss[m][1]}.", '']
E2 = R / 'results/part-epoch2'; e2 = [k for k in mine if (E2 / f'{rp.nm(k)}_slow.json').exists()]; bad = [rp.nm(k) for k in mine if k not in done and k not in e2]
X = []
if e2:
    X = ['## Second-epoch fields (not in the counts above)', '', 'Run only to test a box that was pushed before loading. Code: commit `e71511d`, which differs from `0af6b87` in the loader and in the known-object list for sectors after 55; cleaning, search and cuts are the same files. The result against the box is in the table of pairs.', '', '| Field | Range | 6.5 | 7 | 7.5 | 8 | Forward peaks of z 7.5 and more |', '|---|---|---|---|---|---|---|']
    for k in e2:
        for m, f in (('fast', ''), ('slow', '_slow')):
            r = json.load(open(E2 / f'{rp.nm(k)}{f}.json')); c = r['count']; X.append(f"| {rp.nm(k)} | {m} | " + ' | '.join(f"{c['fwd'][z]}:{c['rev'][z]}" for z in ('6.5', '7', '7.5', '8')) + ' | ' + '; '.join(f"({h['x']:.1f}, {h['y']:.1f}) z {h['z']:.1f}, {np.hypot(h['vx'], h['vy']):.1f} px/day" + (' = ' + ', '.join(o['name'] for o in h['known']).replace('|', '/') if h.get('known') else ', ' + NOTES.get((rp.nm(k), m, f"{h['x']:.0f}"), ('unmatched', ''))[0]) for h in sorted(r['peaks']['fwd'], key=lambda h: -h['z']) if h['good'] and h['z'] >= 7.5) + ' |')
    X.append('')
S += X + ['Known objects not found at 7.5: ' + ('; '.join(LOST) or 'none') + '. Left out because of a one-opposition orbit (arc): ' + ('; '.join(dict.fromkeys(NOORB)) or 'none') + '.', '', 'Claimed but not finished: ' + (', '.join(bad) or 'none') + '.', '', '## Forward peaks with z of 7.5 or more and no known object in the pipeline\'s own list', '', HEAD + ' What I saw |', SEP, *[p[2] for p in sorted((p for p in peaks if p[0] == 'fwd'), key=lambda p: -p[1])], '', '## Reversed peaks with z of 7.5 or more', '', HEAD + ' Note |', SEP, *[p[2] for p in sorted((p for p in peaks + known if p[0] == 'rev'), key=lambda p: -p[1])], '', '## Known objects found blind', '', HEAD + ' Object |', SEP, *[p[2] for p in sorted((p for p in known if p[0] == 'fwd'), key=lambda p: -p[1])], '', (R / 'tools/m/survey_tail.md').read_text().strip(), '']
txt = '\n'.join(S)
for k, v in json.loads((R / 'tools/m/fill.json').read_text()).items(): txt = txt.replace('{' + k + '}', v)
(R / 'SURVEY-M.md').write_text(txt); print('wrote SURVEY-M.md,', len(done), 'fields,', sum(p[0] == 'fwd' for p in peaks), 'unmatched forward peaks', C)
