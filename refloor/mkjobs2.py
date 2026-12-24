"""Jobs of round 2: whole CCDs of 30 min and 10 min sectors that hold boxes of open slow peaks (refloor/boxes.json)."""
import json, subprocess, sys, numpy as np
R = json.load(open('refloor/boxes.json')); O = json.load(open('refloor/jobs.json')); git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True).stdout
FIELDS = [a.split('-') for a in sys.argv[1:]]; seen = {}
def src(f):
    if f not in seen:
        for br in ['lead'] + ['survey-' + c for c in 'bcdehjmn'] + ['linker', 'three-sector', 'chip-gap', 'methods']:
            q = [l for l in git('ls-tree', '-r', '--name-only', 'origin/' + br, 'results').split() if l.endswith(f'{f}_slow.json') and '/part-' in l and 'check' not in l]
            if q: seen[f] = json.loads(git('show', f'origin/{br}:{q[0]}')); break
    return seen[f]
for s, c, k in FIELDS:
    s, c, k = int(s), int(c), int(k); n = f's{s:04}_{c}_{k}'; B = []
    for r in R:
        if (r['sector'], r['cam'], r['ccd']) != (s, c, k) or r['frac'] < .25 or r['fast'] > .5: continue
        J = src(r['src']); h = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - r['px'], h['y'] - r['py'])); b = (J.get('depth') or {}).get('by_rate')
        if not b: b = [[1., 2.7, 16.], [2.7, 4.3, 27.], [4.3, 6., 33.]]          # no depth on file: gate field S19 1-2
        sn = float(np.interp(np.hypot(h['vx'], h['vy']), [(q[0] + q[1]) / 2 for q in b], [q[2] for q in b])); V = 20.5 + 2.5 * np.log10(sn / h.get('z0loc', h['z']))
        B.append(dict(who=r['who'], first=r['src'], first_xy=[round(r['px'], 1), round(r['py'], 1)], first_z=round(r['z'], 1), x=r['x'], y=r['y'], share=r['frac'], margin=15, speed=r['v'], v=[round(float(np.mean(r['vx'])), 2), round(float(np.mean(r['vy'])), 2)], delta=round(r['d1'], 1), V=round(float(V), 2), source='orbits that fit one sector'))
    O[n] = dict(field=[s, c, k], boxes=B)
    for b in B: print(f"| S{s} {c}-{k} | {b['who']} | {b['first']} ({b['first_xy'][0]}, {b['first_xy'][1]}) z {b['first_z']} | {b['share']:.0%} | {b['x'][0]} to {b['x'][1]} | {b['y'][0]} to {b['y'][1]} | {b['speed'][0]} to {b['speed'][1]} | {b['V']} |")
json.dump(O, open('refloor/jobs.json', 'w'), indent=1)
