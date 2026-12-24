"""Compare the check field S19 1-2 with the lead's gate result."""
import json, sys
A='/home/user/run/results/part-check/'; B='/home/user/tess-moving-objects/results/part-gates/'
for m in ('', '_slow'):
    try: a, b = (json.load(open(q + 's0019_1_2' + m + '.json')) for q in (A, B))
    except FileNotFoundError as e: print('missing', e); continue
    print(m or 'fast', 'counts equal', a['count'] == b['count'], 'raw equal', a['raw'] == b['raw'], 'depth', a['depth']['sn'], b['depth']['sn'], 'bins', a['bins'], b['bins'])
    for k in ('fwd', 'rev'):
        x, y = ([(round(h['x'], 1), round(h['y'], 1), round(h['z'], 2)) for h in q['peaks'][k] if h['good']] for q in (a, b)); print(k, len(x), len(y), 'same', len(set(x) & set(y)), 'top', x[:3], y[:3])
