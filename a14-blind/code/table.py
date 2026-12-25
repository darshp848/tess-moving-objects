"""table.py WORKDIR -> a14-blind/IMAGES.md: every image with expected and measured brightness at the peak of the clean sum."""
from maps import mag; from quality import build; from family import *
J = json.load(open(HERE + '/sums.json')); L = json.load(open(HERE + '/ps1_all.json')); build(L); M = {q['id']: q for q in J['images']}; Q = {}
for r in json.load(open(HERE + '/quality.json')): Q.setdefault(r['id'], []).append(r)
o = ['# Every Pan-STARRS image on the strip', '', 'Forced brightness at s = %.2f, t = %.1f, the peak of the clean sum. Expected magnitude: rules, then lowered a little for the light lost in the stack. Ratio: measured / expected brightness. * = one of the five accepted images. Made by an AI program; no astronomer has checked it.' % (J['clean']['near_accepted']['s'], J['clean']['near_accepted']['t']), '', '| Exposure (filter, MJD start, TAI) | Expected mag | 5-sigma limit | Expected S/N | Measured S/N | Ratio | Note |', '|---|---|---|---|---|---|---|']; used = 0
for q in L:
    r = [x for x in Q[q['id']] if 'err' not in x]; m = M.get(q['id'])
    if not r: o.append('| %s | %.2f | | | | | not used: %s |' % (q['id'], q['m'], Q[q['id']][0]['err'])); continue
    if m is None or m['sn'] is None: o.append('| %s | %.2f | %.1f | | | | no value at this place: masked, fixed star, edge, or dropped as too bright or too faint |' % (q['id'], q['m'], r[0]['lim5'])); continue
    used += 1; o.append('| %s%s | %.2f | %.1f | %.1f | %.1f | %.2f +- %.2f | |' % (q['id'], ' *' if m['accepted'] else '', q['m'], r[0]['lim5'], m['expected_sn'], m['sn'], m['measured'], m['error']))
open(HERE + '/IMAGES.md', 'w').write('\n'.join(o) + '\n'); print(len(L), 'images', used, 'with a value')
