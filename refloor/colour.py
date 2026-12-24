"""V - T of recovered known objects, from the light in the stack. python refloor/colour.py
Light: z before local scaling, compared with planted V 20.5 objects (V - T = 0.65) of the same field and speed (depth.by_rate), so what the star
removal takes away cancels. V - T = 0.65 + V_catalogue - V_planted_scale. Peaks of all branches, floor 6.0. Each object and sector counts once."""
import json, subprocess, re, sys, numpy as np
sys.path[:0] = ['.']
git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True).stdout
R = {}; seen = set()
for br in ['lead'] + ['survey-' + c for c in 'bcdehjmn'] + ['linker', 'methods', 'three-sector', 'chip-gap']:
    for l in git('ls-tree', '-r', 'origin/' + br, 'results').splitlines():
        m = re.search(r'results/part-(?!check|mask)[\w-]+/(s\d{4}_\d_\d)(_slow)?\.json$', l)
        if not m or (m[1], m[2]) in seen: continue
        try: d = json.loads(git('show', l.split()[2]))
        except ValueError: continue
        b = (d.get('depth') or {}).get('by_rate')
        if not b or 'peaks' not in d: continue
        seen.add((m[1], m[2])); mode = 'slow' if m[2] else 'fast'; c = [(p + q) / 2 for p, q, _ in b]; sn = [v for *_, v in b]; days = 25 if d['sector'] < 27 else 26
        on = {o['name']: o['on_chip'] for o in d.get('known_in_range', [])}
        for h in d['peaks']['fwd']:
            k = h.get('known') or []
            if not k or not h['good'] or h['z'] < 7.5 or k[0].get('V') is None or not k[0]['sep'] <= 3 or len(k) > 1 and k[1]['sep'] < 6: continue
            z = h.get('z0loc', h['z']); w = h['segd']; full = min(w) > .35 * np.median(w)          # on the chip all the time
            if not full or z > 40: continue
            r = float(np.hypot(h['vx'], h['vy'])); V = 20.5 + 2.5 * np.log10(np.interp(r, c, sn) / z); R[mode, k[0]['name'], m[1][:5]] = dict(range=mode, name=k[0]['name'], field=m[1], px_day=round(r, 2), delta=round(h['delta'], 1), z=round(z, 1), V_cat=k[0]['V'], VT=round(.65 + k[0]['V'] - V, 2))
L = list(R.values()); O = dict(fields=len(seen), n=len(L), objects=L, summary={}); s = lambda v: dict(n=len(v), median=round(float(np.median(v)), 2), error=round(float(1.253 * 1.4826 * np.median(abs(v - np.median(v))) / np.sqrt(len(v))), 2), scatter=round(float(1.4826 * np.median(abs(v - np.median(v)))), 2))
for mode in ('fast', 'slow'):
    for t, f in (('z 7.5 to 40', lambda o: 1), ('z 7.5 to 10', lambda o: o['z'] < 10), ('z 10 to 20', lambda o: 10 <= o['z'] < 20), ('z 20 to 40', lambda o: o['z'] >= 20), ('V_cat under 21', lambda o: o['V_cat'] < 21), ('V_cat 21 to 22', lambda o: 21 <= o['V_cat'] < 22), ('V_cat 22 and over', lambda o: o['V_cat'] >= 22), ('sectors 1 to 26', lambda o: int(o['field'][1:5]) < 27), ('sectors 27 and later', lambda o: int(o['field'][1:5]) > 26), ('1 to 2.7 px/day', lambda o: o['px_day'] < 2.7 and mode == 'slow'), ('2.7 to 4.3', lambda o: 2.7 <= o['px_day'] < 4.3 and mode == 'slow'), ('4.3 to 6', lambda o: 4.3 <= o['px_day'] and mode == 'slow')):
        v = np.array([o['VT'] for o in L if o['range'] == mode and f(o)])
        if len(v) > 4: O['summary'][f'{mode}, {t}'] = s(v); print(mode, t, s(v))
json.dump(O, open('refloor/colour.json', 'w'), indent=0)
