"""Tables for REFLOOR.md and the peak list for the linking desk. python refloor/table.py"""
import json, glob, csv, numpy as np
D = [json.load(open(f)) for f in sorted(glob.glob('results/part-refloor/*_slow_floor5.json'))]; T1, T2, T3, P = [], [], [], []
for d in D:
    if 'lists' not in d:          # the known-answer field, written by search/field.py
        continue
    n = f"S{d['sector']} {d['cam']}-{d['ccd']}" + ('' if d['tiles'] == 64 else f", rows {d['rows'][0]} to {d['rows'][1]}"); L = d['lists']; name = lambda h: h['known'][0]['name']
    kn = {fl: {name(h): (h['z'], h['known'][0]['V'], h['known'][0]['sep']) for h in reversed(L[fl]['peaks']['fwd']) if h['good'] and h.get('known')} for fl in L}; new = {k: v for k, v in kn['5.0'].items() if k not in kn['6.0']}
    for fl in ('6.0', '5.0'):
        c = L[fl]['count']; T1.append(f"| {n} | {fl} | {c['fwd']['6.5']} / {c['fwd']['7']} / {c['fwd']['7.5']} | {c['rev']['6.5']} / {c['rev']['7']} / {c['rev']['7.5']} | {len(kn[fl])}{'' if fl == '6.0' or not new else ', new: ' + ', '.join(f'{k} (V {v[1]:.1f}, z {v[0]:.1f}, {v[2]} px off)' for k, v in new.items())} |")
    pl = {q['who']: q for q in d.get('plants', [])}; fo = {q['who']: q for q in d.get('rescored', []) if q['dir'] == 'place'}; pf = {q['who']: q for q in d.get('plants_forced', []) if q['n']}; lk = [q for q in d.get('links', []) if 'chance' not in q]; ch = {q['chance']['who']: q['chance'] for q in d.get('links', []) if 'chance' in q}
    for b in d['boxes']:
        ex = b['x'][0] == b['x'][1]; f5, f6 = [sorted([h for h in b['found'][k] if h['good'] and h['z'] >= (6.0 if ex else 6.5)], key=lambda h: -h['z']) for k in ('5.0', '6.0')]; old = {(h['x'], h['y']) for h in f6}
        tx = '; '.join(f"({h['x']:.1f}, {h['y']:.1f}) z {h['z']:.2f}{'' if (h['x'], h['y']) in old else ' NEW with 5.0'}{' = ' + h['known'][0] if h['known'] else ''}" for h in f5) or 'nothing'
        if lk: tx += '. Orbit: ' + ('; '.join(f"({q['x']}, {q['y']}) {q['verdict']}" for q in lk if q['who'] == b['who']) or '-') + (f". Chance links {ch[b['who']]['expected_links']}" if b['who'] in ch else '')
        p = pl.get(b['who']); q = fo.get(b['who']); g = pf.get(b['who'])
        T2.append(f"| {n} | {b['who']} | " + (f"{b['x'][0]:.0f}, {b['y'][0]:.0f}" if ex else f"x {b['x'][0]:.0f} to {b['x'][1]:.0f}, y {b['y'][0]:.0f} to {b['y'][1]:.0f} ({b['share']:.0%})") + f" | {tx} | " + (f"{p['found_6.5_floor5']} and {p['found_6.5_floor6']} of {p['n']}, median z {p['z_quartiles'][1]} at V {p['V']:.1f}" if p else '-') + ' | ' + (f"{q['fixed']} ({q['base']}); planted {g['fixed_quartiles'][1] if g else '?'} ({g['base_quartiles'][1] if g else '?'}); highest of {q.get('controls', 40)} copies {q['best_control_fixed']}" if q and 'fixed' in q else '-') + ' |')
    rs = {(q['dir'], q['x'], q['y']): q for q in d.get('rescored', [])}
    for nm in ('fwd', 'rev'):
        s6 = {(round(h['x'], 3), round(h['y'], 3)) for h in L['6.0']['peaks'][nm] if h['good']}
        for h in L['5.0']['peaks'][nm]:
            if not h['good']: continue
            r = rs.get((nm, round(h['x'], 1), round(h['y'], 1)), {}); P.append(dict(sector=d['sector'], cam=d['cam'], ccd=d['ccd'], rows=f"{d['rows'][0]}-{d['rows'][1]}", floor=5.0, in_floor6_list=int((round(h['x'], 3), round(h['y'], 3)) in s6), dir=nm, tref=round(d['tref'], 4), x=round(h['x'], 2), y=round(h['y'], 2), vx=round(h['vx'], 3), vy=round(h['vy'], 3), delta=round(h['delta'], 2), va=h['va'], vb=h['vb'], tx=h['tx'], ty=h['ty'], z=round(h['z'], 2), z_before_local=round(h.get('z0loc', h['z']), 2), z_grid=round(h['z0'], 2), rescored_base=r.get('base', ''), rescored_fixed=r.get('fixed', ''), known=name(h) if h.get('known') else ''))
print('| Field | Floor | Forward over 6.5 / 7 / 7.5 | Reversed over 6.5 / 7 / 7.5 | Known objects over 6.5 |\n|---|---|---|---|---|'); print('\n'.join(T1))
print('\n| Field | Object or first peak | Predicted place (share of orbits) | Blind, floor 5.0 | Planted objects found over 6.5, floor 5.0 and 6.0 | Forced: fixed (base) |\n|---|---|---|---|---|---|'); print('\n'.join(T2))
w = csv.DictWriter(open('results/part-refloor/PEAKS-FLOOR5.csv', 'w'), list(P[0])); w.writeheader(); w.writerows(P)
