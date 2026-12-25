"""p1_*.json, p2_*.json -> open/tess.json and open/TESS.md"""
import json, os, datetime, numpy as np
from pathlib import Path
R = Path(os.environ['R']); SC = Path(os.environ['S']) / 'tess'; now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
TR = {o['no']: o for o in json.load(open(os.environ['S'] + '/work/tracks.json'))}; J = dict(written=now, second_sector={}, controls=[], reload={}, field_46_1_4=None); T1, T2, T3 = [], [], []
for f in sorted(SC.glob('p1_*.json')):
    d = json.load(open(f)); c = d['chip']; ch = 'S%d %d-%d' % tuple(c); K = [(k, m, v, t) for k, v in d['controls'].items() for m, t in v['mode'].items()]
    for k, m, v, t in K: hit = t['best'] >= 5 and max(t['miss_px']) < 3; J['controls'].append(dict(chip=ch, name=v['name'], V=v['V'], r_au=v['r'], rate_px_day=v['rate'], z=t['best'], chance=t['chance'], miss_px=t['miss_px'], found=hit))
    nf = sum(o['found'] for o in J['controls'] if o['chip'] == ch); nc = len(K)
    for no, s in d['signals'].items():
        for m, t in s['mode'].items():
            p = t.get('planted')
            if not p or 'same_flux' not in p: continue
            a, b = p['same_flux'], p['half_mag_fainter']; back = b['found5'] / max(b['n'], 1)
            g_ = SC / f'joint1_{no}.json'; v = ('passes: one orbit with its own sector, chance %.2f' % json.load(open(g_))['prob'] if g_.exists() else 'known object GCT0044, used as control' if no == 'C69' else 'strong: joint fit needed') if t['best'] >= 6 and t['chance'] < .02 else 'light at S/N 5 or more: look closer' if t['best'] >= 5 else 'false (F2)' if back >= .95 and t['good'] >= .95 and nf else 'not seen, but no F2: this sector is not deep enough'
            e = dict(chip=ch, mode=m, z=t['best'], chance=t['chance'], moved_clouds=t['moved'], moved_median_95_max=t['moved_pct_5_50_95_max'][1:], cloud_on_good_pixels=t['good'], place=[t['x'], t['y']], radec=[t['ra'], t['dec']], btjd=t['btjd'], V=t['V'], V_expected=s['V_pred'], copies_same_flux={k: a[k] for k in ('V', 'n', 'found5', 'median', 'higher_than_observed')}, copies_half_mag_fainter={k: b[k] for k in ('V', 'n', 'found5', 'median')}, controls_found='%d of %d' % (nf, nc), verdict=v)
            J['second_sector'].setdefault(no, []).append(e); T1.append(f"| {no} | {ch} | {t['best']:.1f} | {t['chance']:.3f} | {t['moved_pct_5_50_95_max'][2]:.1f} | {a['found5']}/{a['n']} (median {a['median']}) | {b['found5']}/{b['n']} | {a['higher_than_observed']}/{a['n']} | {nf} of {nc} | {v} |")
J['with_ground_places'] = {}; T4 = []; T5 = []
for f in sorted(SC.glob('p3_*.json')):
    d = json.load(open(f)); t = d['test']; p = d.get('planted')
    if not p: continue
    ch = 'S%d %d-%d' % tuple(d['chip']); g = t['joint'] if isinstance(t['joint'], dict) else dict(chance=0.); C = [o for v in d.get('controls', {}).values() for o in v['mode'].values()]; nf = sum(o['best'] >= 5 and max(o['miss_px']) < 3 for o in C); J['with_ground_places'].setdefault(d['no'], []).append(d)
    cx = d.get('chance_without_source', {}).get('chance', t['chance']); t['best'] = t.get('best_fine', t['best']); ok = t['best'] >= 6 and cx <= .01 and g['chance'] >= .01 and abs(t['V'] - t['V_expected']) <= 1; low = sum(a[0] <= t['best'] for a in p[0]['all'])
    v = 'passes the written rule' if ok else 'light at the predicted place, higher than all moved bundles, but under the limit of 6: not passed' if t['best'] >= 4 and cx <= .002 else 'false (F2)' if p[1]['best_at_5'] >= .95 * p[1]['n'] and d['bundle_on_chip'] >= .95 and nf else 'not seen; no F2 (copies not found often enough)'
    T4.append(f"| {d['no']} | {ch} | {d['region'][0]} x {d['region'][1]} | {d['bundle_on_chip']:.2f} | {t['best']:.1f} | {cx:.3f} | {p[0]['V']:.2f}: {p[0]['best_at_5']}/{p[0]['n']} | {p[1]['V']:.2f}: {p[1]['best_at_5']}/{p[1]['n']} | {low}/{p[0]['n']} | {nf} of {len(C)} | {v} |")
for f in sorted(SC.glob('p2_*.json'), key=lambda f: int(f.stem[4:])):
    r = json.load(open(f)); J['reload'][r['no']] = r; r['rules'] = [q for q in r['rules'] if q != 'F3 wide' or any(a > max(1.6, b) for a, b in zip(r['width']['ratio'], r['width']['copies_ratio_95']))]; q_ = r.get('without_catalogued_asteroids') or {}; r['rules'] = [q for q in r['rules'] if q != 'F5'] + (['F5'] if r['no'][0] == 'C' and r['z'] >= 4 and q_.get('z', 9) < 4 and q_['z'] < .5 * q_['z_expected'] else []); p = r['planted']; T2.append(f"| {r['no']} | {r['z_survey']:.1f} | {r['z']:.1f} | {p['z_pct_5_50_95'][0]:.1f} / {p['z_pct_5_50_95'][1]:.1f} | {p['share_over_6p5']:.2f} | {p['empty_places_pct_50_95_max'][1]:.1f} | {r['width']['ratio'][0]:.1f} x {r['width']['ratio'][1]:.1f} ({r['width']['copies_ratio_95'][0]:.1f}) | {r['half_ratio']:.2f} ({r['half_diff_sigma']:.1f}) | {r['z_without_bright']:.1f} | {r['z_forward_orbits']} / {r['z_backward_orbits']} | {', '.join(q + (' (narrowly)' if q == 'F3 wide' and all(a <= 1.15 * b for a, b in zip(r['width']['ratio'], r['width']['copies_ratio_95'])) else '') for q in r['rules']) or 'none'} |")
for no, r in J['reload'].items():
    if 'without_catalogued_asteroids' in r and r['lent_light']['largest']: a, l = r['without_catalogued_asteroids'], r['lent_light']; b = l['largest'][0]; T3.append(f"| {no} | {a['bins_cut']} | {r['z']:.1f} | {a['z']:.1f} | {a['z_expected']:.1f} | {r['flux']:.2f} | {l['sum']:.2f} | {b[1]} ({b[2]}, {b[0]:.2f}) |")
for f in sorted(SC.glob('p4_*.json')):
    r = json.load(open(f)); J.setdefault('no_ground_place', {}).setdefault(r['no'], []).append(r); p = r.get('planted')
    if p: ok = r['coarse'] >= r['limit'] and r['chance'] <= .01 and isinstance(r['joint'], dict) and r['joint']['chance'] >= .01 and abs(r['V'] - r['V_expected']) <= 1 and not r['listed_near']; T5.append(f"| {r['no']} | S{r['chip'][0]} {r['chip'][1]}-{r['chip'][2]} | {r['region'][0]} x {r['region'][1]} | {r['on_good_pixels']:.2f} | {r['coarse']:.1f} / {r['fine']:.1f} | {r['limit']:.1f} | {r['chance']:.3f} | {p[0]['V']}: {p[0]['over_limit']}/{p[0]['n']} | {p[1]['V']}: {p[1]['over_limit']}/{p[1]['n']} | {'passes the written rule' if ok else 'not seen'} |")
f = SC / 'ast_46_1_4.json'
if f.exists(): J['field_46_1_4'] = json.load(open(f))
for n in ('joint39', 'joint28'):
    if (SC / f'{n}.json').exists(): J[n] = json.load(open(SC / f'{n}.json'))
json.dump(J, open(R / 'tess.json', 'w'), indent=0); notes = (R / 'code/tess/notes.md').read_text() if (R / 'code/tess/notes.md').exists() else ''
(R / 'TESS.md').write_text(f"""# TESS checks of the open signals (session open-1)

Written {now} by a program from `open/tess.json`. No astronomer has checked this work. Nothing was sent to anyone. Rules: `open/RULES.md`. Programs: `open/code/tess/`.

{notes}
## 1. Neighbouring sectors (rule F2)
S/N = best sum over 5000 orbits of the cloud. Chance = share of up to 300 clouds moved on the same chip that do as well. Copies = moving stars put into the raw binned frames before cleaning, found at S/N 5 or more within 3 px. "Beat the box" = copies of the same flux that give more than the box does.

| signal | chip | S/N in the box | chance | 95% of moved clouds under | copies, same flux | copies, 0.5 mag fainter | beat the box | known objects found | result |
|---|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(T1) + '\n\nKnown objects treated the same way (track in the other sector blurred, then cloud, then box):\n\n| chip | object | V | r au | px/day | S/N | chance | miss px | found |\n|---|---|---|---|---|---|---|---|---|\n' + '\n'.join(f"| {o['chip']} | {o['name']} | {o['V']} | {o['r_au']} | {o['rate_px_day']} | {o['z']} | {o['chance']} | {o['miss_px']} | {'yes' if o['found'] else 'no'} |" for o in J['controls']) + """

## 1b. Signals with ground places, followed into another sector
Boxes and rule were pushed before loading: `open/pred/<signal>_tess.md`. "Copies as low" = copies of the expected brightness whose best sum is no higher than that of the signal: a small share speaks against the signal.

| signal | chip | region px | share on chip | best S/N | chance | copies at S/N 5+, expected V | 0.5 mag fainter | copies as low | known objects found | result |
|---|---|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(T4) + """

## 1c. Signals without a ground place, large regions
Limit = the larger of 6 and what 1 in 100 moved bundles reach. S/N: coarse search / after following the peak.

| signal | chip | region px | share on good pixels | S/N | limit | chance | copies over the limit, expected V | 0.5 mag fainter | result |
|---|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(T5) + """

## 2. First sector loaded again, cleaned in another way (rules F3, F4)
Best path within 2 px of the survey's path. Copies have the survey's V and were put in beside the path. Width: signal over star, long x short axis; in brackets the value that 95% of single copies stay under. Halves: weaker over stronger flux (difference in sigma).

| signal | S/N survey | S/N now | copies 5% / median | copies over 6.5 | empty places, 95% under | width | halves | S/N without bright neighbours | forward / backward orbits | rule |
|---|---|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(T2) + '''

### 2b. The same path without the hours in which a listed asteroid (V 15 to 24) is within 3 pixels
"Expected" = what a steady source of the measured flux keeps when these hours are left out. Lent light = catalogue light on the path, to be compared with the flux.

| signal | hours cut | S/N now | S/N without | expected | flux e/s | lent light e/s | largest single lender (V, e/s) |
|---|---|---|---|---|---|---|---|
''' + '\n'.join(T3) + '\n'); print(len(T1), len(T2), 'rows')
