"""Collects res/*.json into open/ztf.json and the table of open/ZTF.md (between the marks)."""
import json, glob, os
S = os.environ['S'] + '/ztf/res/'; R = os.environ['R']; J = {}; T = []
def verdict(o):
    if 'sn' not in o: return 'no test: fewer than 3 usable images'
    a, b = o['planted']['V'], o['planted']['V+0.7']; fa, fb = a['and_right_place'] / a['of'], b['and_right_place'] / b['of']
    if o['p'] < .01: return 'POINTER: above all moved clouds; needs unused images'
    if fb >= .95: return 'false by F1 (recovery at 0.7 mag fainter 95% or more)'
    if fb >= .8: return 'probably false (F1, 5 to 20% not recoverable); still open'
    if fa >= .95: return 'not there at the TESS brightness; fainter by 0.7 mag not excluded. Counts against it; open'
    return 'no decision: images too shallow'
order = open(os.environ['S'] + '/ztf/order.txt').read().split()
for no in sorted({os.path.basename(f).split('_')[0] for f in glob.glob(S + '*_32.json')}, key=lambda n: order.index(n) if n in order else -1):
    o = json.load(open(f'{S}{no}_32.json')); o['verdict'] = verdict(o) if no[0] == 'C' else 'control'; J[no] = o
    if 'sn' not in o: T.append(f"| {no} | {o['n']} | | | | | | | {o['verdict']} |"); continue
    a, b = o['planted']['V'], o['planted']['V+0.7']; T.append(f"| {no} | {o['n']} / {o['nights']} | {o['V']:.1f} | {o['expected_sn']:.0f} / {o['expected_sn_07']:.0f} | {o['sn']:.1f} | {o['ctrl_max']:.1f} (median {o['ctrl_med']:.1f}) | {o['p']:.3f} | {a['and_right_place']} of {a['of']}, {b['and_right_place']} of {b['of']} | {o['verdict']} |")
for f in glob.glob(S + 'cfht_C*.json') + glob.glob(S + '*_halves.json'): J[os.path.basename(f)[:-5]] = json.load(open(f))
json.dump(J, open(R + '/ztf.json', 'w'), indent=1)
p = R + '/ZTF.md'; s = open(p).read(); a, b = '<!-- table -->', '<!-- end -->'; i, j = s.index(a) + len(a), s.index(b); open(p, 'w').write(s[:i] + '\n| Signal | Images / nights | V (TESS) | S/N expected: TESS brightness / 0.7 mag fainter | Best S/N in the cloud | Highest of 168 moved clouds | p | Planted stars found: V, V + 0.7 | Reading |\n|---|---|---|---|---|---|---|---|---|\n' + '\n'.join(T) + '\n' + s[j:]); print('\n'.join(T))
