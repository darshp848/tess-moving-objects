"""Table of finished fields and of peaks z >= 7.5, from results/part-d. Writes results/part-d/peaks.csv."""
import json, sys, csv
from pathlib import Path
sys.path.insert(0, '/home/user/run')
from search import cuts
P = Path('/home/user/tess-moving-objects/results/part-d'); rows = []; tot = {}
note = json.load(open(P/'notes.json')) if (P/'notes.json').exists() else {}
print('| Field | Range | Fwd 6.5 / 7 / 7.5 | Rev 6.5 / 7 / 7.5 | S/N at V 20.5, by speed | Noisy | Min |'); print('|---|---|---|---|---|---|---|')
for f in sorted(P.glob('s????_?_?*.json')):
    if 'known' in f.name: continue
    mode = 'slow' if 'slow' in f.name else 'fast'; r = json.load(open(f)); name = f.stem.replace('_slow', '')
    for n in ('fwd', 'rev'):
        for h in r['peaks'][n]: h['good'] = bool(cuts.good(h, mode=mode))        # current segment test for every field
    c = {n: [sum(h['good'] and h['z'] >= t for h in r['peaks'][n]) for t in (6.5, 7, 7.5)] for n in ('fwd', 'rev')}
    for n in c:
        a = tot.setdefault((mode, n), [0, 0, 0]); a[:] = [x+y for x, y in zip(a, c[n])]
    print(f"| {name} | {mode} | {' / '.join(map(str, c['fwd']))} | {' / '.join(map(str, c['rev']))} | {', '.join(str(b[2]) for b in r['depth'].get('by_rate', []))} | {'yes' if r['noisy'] else 'no'} | {sum(r['seconds'].values())/60:.0f} |")
    kf = f.with_name(f.stem+'_known.json'); K = json.load(open(kf)) if kf.exists() else None
    for n in ('fwd', 'rev'):
        for h in r['peaks'][n]:
            if h['z'] < 7.5 or not h['good']: continue
            k = '' if K is not None else 'known check pending'; ra = dec = ''
            for q in (K or {}).get(n, []):
                if abs(q['x']-h['x'])+abs(q['y']-h['y']) < .02:
                    ra, dec = round(q['track']['ra'][4], 4), round(q['track']['dec'][4], 4); k = '; '.join(f"{o['cls']} {o['name']} V {o['V']}"+(f" off {o['off_px']} px, shift {o['shift_deg']} deg" if 'off_px' in o else '') for o in q['objects'] if o['cls'] != 'CROSS' or n == 'fwd')+(f"; {len(q['itf'])} tracklets" if q['itf'] else '')
            rows.append(dict(field=name, mode=mode, dir=n, x=round(h['x'], 1), y=round(h['y'], 1), vx=round(h['vx'], 2), vy=round(h['vy'], 2), rate=round((h['vx']**2+h['vy']**2)**.5, 2), delta=round(h['delta'], 1), z=round(h['z'], 2), tref=round(r['tref'], 3), ra=ra, dec=dec, V=round(h.get('vet', {}).get('V', 0), 1), shape=round(h.get('vet', {}).get('shape', 0), 2), known=k, note=next((v for k, v in note.items() if k.startswith(f'{name}_{mode}_{n}_') and max(abs(float(a)-b) for a, b in zip(k.split('_')[-2:], (h['x'], h['y']))) <= 1), '')))
print(); [print(k, v) for k, v in tot.items()]; print()
if rows:
    w = csv.DictWriter(open(P/'peaks.csv', 'w'), rows[0]); w.writeheader(); w.writerows(rows)
    for r in rows: print(' | '.join(str(v) for v in r.values()))
