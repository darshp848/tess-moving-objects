"""Do the peak lists reproduce the count blocks, and the report's table at z 7.5?"""
import collections, math
from common import *
recs, dup = load()
S = [q for q in recs if q['group'] == 'survey']; bad = 0
for q in S:
    for n in ('fwd', 'rev'):
        for t, c in q['r']['count'][n].items():
            k = sum(h['good'] and h['z'] >= float(t) for h in q['r']['peaks'][n])
            if k != c: bad += 1; print('count block differs', q['path'], n, t, c, k)
print('blocks that differ', bad, 'min z in lists', {m: min(h['z'] for q in S if q['key'][3] == m for n in ('fwd', 'rev') for h in q['r']['peaks'][n]) for m in ('fast', 'slow')})
print('peaks without good flag', sum('good' not in h for q in S for n in ('fwd', 'rev') for h in q['r']['peaks'][n]))
sp = lambda h: math.hypot(h['vx'], h['vy'])
def tab(S, name):
    for lab, m, lo, hi in (('slow', 'slow', 0, 99), ('fast <14', 'fast', 0, 14), ('fast >=14', 'fast', 14, 99)):
        F = [h for q in S if q['key'][3] == m for h in q['r']['peaks']['fwd'] if h['good'] and h['z'] >= 7.5 and lo <= sp(h) < hi]; R = [h for q in S if q['key'][3] == m for h in q['r']['peaks']['rev'] if h['good'] and h['z'] >= 7.5 and lo <= sp(h) < hi]
        print(name, lab, 'fwd', len(F), 'known (field "known" not empty)', sum(bool(h.get('known')) for h in F), 'rev', len(R), 'speed range', round(min(map(sp, F + R)), 2), round(max(map(sp, F + R)), 2))
tab(S, 'survey')
print('known entry example', next(h['known'] for q in S for h in q['r']['peaks']['fwd'] if h.get('known')))
print('peaks z<7.5 with key known present', sum('known' in h for q in S for h in q['r']['peaks']['fwd'] if h['z'] < 7.5), 'non-empty', sum(bool(h.get('known')) for q in S for h in q['r']['peaks']['fwd'] if h['z'] < 7.5), 'of', sum(h['z'] < 7.5 for q in S for h in q['r']['peaks']['fwd']))
print('rev with known key', sum('known' in h for q in S for h in q['r']['peaks']['rev']))
print('note:', [(q['path'], q['r']['note']) for q in recs if 'note' in q['r']])
print('--- known objects')
B = ((0, 20), (20, 21), (21, 21.5), (21.5, 22), (22, 22.5), (22.5, 99))
for m in ('fast', 'slow'):
    K = [(q, o) for q in S if q['key'][3] == m for o in q['r']['known_in_range']]
    print(m, 'entries', len(K), 'V range', min(o['V'] for _, o in K if o['V'] is not None), max(o['V'] for _, o in K if o['V'] is not None), 'V None', sum(o['V'] is None for _, o in K), 'rate', min(o['rate'] for _, o in K), max(o['rate'] for _, o in K), 'keys', collections.Counter(k for _, o in K for k in o))
    K = [(q, o) for q, o in K if o['on_chip'][1] - o['on_chip'][0] >= 20 and o['r'] >= 4.5]
    print('  selected', len(K), 'distinct names', len({o['name'] for _, o in K}))
    for lo, hi in B: k = [(o['z'] or 0) >= 7.5 for _, o in K if lo <= o['V'] < hi]; print('  ', lo, hi, sum(k), len(k))
    for lim in (21, 22, 22.5): k = [(o['z'] or 0) >= 7.5 for _, o in K if o['V'] < lim]; print('   V <', lim, sum(k), len(k), 'missed', len(k) - sum(k), 'distinct', len({o['name'] for _, o in K if o['V'] < lim}))
    import re
    C = [(o, (o['z'] or 0) >= 7.5) for _, o in K if o['V'] < 22 and re.match(r'^(\d*[CPDXAI]/|\d+[PDI]\b)', o['name'])]; print('   comets by name, V<22: found', sum(h for _, h in C), 'of', len(C), sorted({o['name'] for o, _ in C}))
