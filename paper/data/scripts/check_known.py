"""Known objects: does 'z >= 7.5' in known_in_range mean 'in the list after the cuts'?  And comet / numbered / unnumbered split."""
import re, collections
from common import *
recs, _ = load(); S = [q for q in recs if q['group'] == 'survey']
com = lambda n: bool(re.match(r'^(\d*[CPDXAI]/|\d+[PDI]\b)', n)); num = lambda n: bool(re.match(r'^\(\d+\)', n))
for m in ('fast', 'slow'):
    R = []
    for q in S:
        if q['key'][3] != m: continue
        P = q['r']['peaks']['fwd']
        for o in q['r']['known_in_range']:
            if o['on_chip'][1] - o['on_chip'][0] < 20 or o['r'] < 4.5: continue
            hs = [h for h in P if o['name'] in [k['name'] for k in h.get('known') or []]]; g = [h['z'] for h in hs if h['good']]
            R.append((q['key'], o, (o['z'] or 0) >= 7.5, max(g, default=0) >= 7.5, max([h['z'] for h in hs], default=0)))
    for a, b in ((0, 21), (0, 22), (21, 21.5), (21.5, 22), (22, 22.5), (0, 22.5)):
        X = [r for r in R if a <= r[1]['V'] < b]; print(m, a, b, 'n', len(X), 'report rule', sum(r[2] for r in X), 'peak passes the cuts', sum(r[3] for r in X))
    print('  differ:', [(r[0][:3], r[1]['name'], r[1]['V'], round(r[1]['z'], 1), 'listed peak z', round(r[4], 1)) for r in R if r[2] != r[3]])
    print('  matched z in list but z in known_in_range different:', sum(abs((r[1]['z'] or 0) - r[4]) > 1e-6 and max(r[4], r[1]['z'] or 0) >= 6.5 for r in R))
    X = [r for r in R if r[1]['V'] < 22]
    for nm, f in (('comet by name', com), ('numbered', num), ('other', lambda n: not com(n) and not num(n))): y = [r for r in X if f(r[1]['name'])]; print('  V<22', nm, len(y), 'report rule', sum(r[2] for r in y), 'cuts', sum(r[3] for r in y))
    odd = sorted({r[1]['name'] for r in R if not num(r[1]['name']) and not re.fullmatch(r'\d{4} [A-Z]{2}\d*', r[1]['name'])}); print('  names of other form:', odd)
    print('  missed V<21:', [(r[0][:3], r[1]['name'], r[1]['V']) for r in R if r[1]['V'] < 21 and not r[2]])
