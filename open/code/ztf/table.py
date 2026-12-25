"""Collects res/*.json into open/ztf.json and the table of open/ZTF.md (between the marks)."""
import json, glob, os
S = os.environ['S'] + '/ztf/res/'; R = os.environ['R']; J = {}; T = []
def verdict(o):
    if 'sn' not in o: return 'no test: fewer than 3 usable images'
    a, b = o['planted']['V'], o['planted']['V+0.7']; fa, fb = a['and_right_place'] / a['of'], b['and_right_place'] / b['of']
    if o['p'] < .01: return {'C54': 'POINTER, then passed on unused images (S/N 10.1): see below', 'C35': 'POINTER, then passed on unused images (S/N 15.3): see below', 'C44': 'POINTER, then passed on unused images (S/N 7.1): see below', 'C50': 'POINTER, then passed on unused images (S/N 7.1, small margin): see below', 'C57': 'POINTER; no usable unused images in ZTF'}.get(o['no'], 'POINTER: above all moved clouds; needs unused images')
    x = f"{S}extra_{o['no']}.json"
    if os.path.exists(x):
        x = json.load(open(x)); n = x['planted'] + b['of']; l = x['lost_by_F1'] + b['of'] - b['and_right_place']; t = f'{l} of {n} stars 0.7 mag fainter lost'
        return ('false by F1: ' if l / n < .05 else 'probably false (F1, 5 to 20% lost), open: ' if l / n <= .2 else 'open by the letter of F1; not there at the TESS brightness: ') + t
    at = b.get('above_true_cloud')
    if at is not None and at / b['of'] >= .95: return 'counts strongly against it; open until more stars are planted (20 only)'
    if fb >= .95: return 'false by F1 (recovery at 0.7 mag fainter 95% or more)'
    if fb >= .8: return 'probably false (F1, 5 to 20% not recoverable); still open'
    if fa >= .95: return 'not there at the TESS brightness; fainter by 0.7 mag not excluded. Counts against it; open'
    return 'no decision: ' + ('star leftovers' if o['no'] == 'C10' else 'images too shallow') + (f'; at the TESS brightness {a["and_right_place"]} of {a["of"]} would be found' if fa >= .8 else '')
order = "K1 K2 K3 C16 C33 C59 C6 C4 C5 C19 C27 C10 C35 C46 C44 C49 C67 C61 C54 C47 C50 C57 C13 C25 C72 C39 C28".split()
for no in sorted({os.path.basename(f).split('_')[0] for f in glob.glob(S + '*_32.json')}, key=lambda n: order.index(n) if n in order else -1):
    o = json.load(open(f'{S}{no}_32.json')); o['verdict'] = verdict(o) if no[0] == 'C' else 'control'; J[no] = o
    if 'sn' not in o: T.append(f"| {no} | {o['n']} | | | | | | | | {o['verdict']} |"); continue
    a, b = o['planted']['V'], o['planted']['V+0.7']; T.append(f"| {no} | {o['n']} / {o['nights']} | {o['V']:.1f} | {o['expected_sn']:.0f} / {o['expected_sn_07']:.0f} | {o['sn']:.1f} | {o['ctrl_max']:.1f} (median {o['ctrl_med']:.1f}) | {o['p']:.3f} | {a['and_right_place']} of {a['of']}, {b['and_right_place']} of {b['of']} | {a.get('above_true_cloud', '-')}, {b.get('above_true_cloud', '-')} | {o['verdict']} |")
for f in glob.glob(S + 'cfht_C*.json') + glob.glob(S + '*_halves.json') + glob.glob(S + 'extra_*.json') + glob.glob(S + 'depth_*.json'): J[os.path.basename(f)[:-5]] = json.load(open(f))
json.dump(J, open(R + '/ztf.json', 'w'), indent=1)
p = R + '/ZTF.md'; s = open(p).read(); a, b = '<!-- table -->', '<!-- end -->'; i, j = s.index(a) + len(a), s.index(b); open(p, 'w').write(s[:i] + '\n| Signal | Images / nights | V (TESS) | S/N expected: TESS brightness / 0.7 mag fainter | Best S/N in the cloud | Highest of 168 moved clouds | p | Planted stars found: V, V + 0.7 | Planted stars above the best of the true cloud: V, V + 0.7 | Reading |\n|---|---|---|---|---|---|---|---|---|---|\n' + '\n'.join(T) + '\n' + s[j:]); print('\n'.join(T))
