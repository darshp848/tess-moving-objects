"""Complete the two list queries that were cut at 2,000 rows: same box, one query per month. Then write one small file without the doubled fields."""
import copy, datetime as dt, json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
Q = json.load(open('noirlab_queries.json'))['queries']; R = json.load(open('noirlab_lists.json')); U = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=2000&sort=dateobs_center'
def ask(b):
    for k in (1, 2):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(b).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}), timeout=50).read())
        except Exception as e: err = f'{type(e).__name__} {str(e)[:100]}'
    return {'error': err}
def parts(b):
    a, z = [dt.date.fromisoformat(x) for x in next(s for s in b['search'] if s[0] == 'caldat')[1:]]; out = []
    while a <= z:
        n = min((a.replace(day=1) + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1), z); c = copy.deepcopy(b)
        for s in c['search']:
            if s[0] == 'caldat': s[1:] = [str(a), str(n)]
        out.append(c); a = n + dt.timedelta(days=1)
    return out
for i in [i for i, r in enumerate(R) if isinstance(r, list) and len(r) >= 2000]:
    P = parts(Q[i]['body'])
    with ThreadPoolExecutor(3) as ex: A = list(ex.map(ask, P))
    bad = [a for a in A if isinstance(a, dict)]; rows = [x for a in A if isinstance(a, list) for x in a[1:]]
    print(i, Q[i]['object'], [s for s in Q[i]['body']['search'] if s[0] in ('caldat', 'ra_center', 'dec_center')], '| before', len(R[i]) - 1, 'now', len(rows), 'rows; per month', [len(a) - 1 for a in A if isinstance(a, list)], 'errors', bad)
    if not bad and len(rows) >= len(R[i]) - 1: R[i] = [R[i][0]] + rows
json.dump(R, open('noirlab_lists.json', 'w'))
S = [{'query': i, 'object': Q[i]['object'], 'rows': [{k: v for k, v in x.items() if ':' not in k} for x in r[1:]]} for i, r in enumerate(R)]
json.dump(S, open('lists.json', 'w'), separators=(',', ':')); import os; print('lists.json', os.path.getsize('lists.json') // 1000, 'kB;', round(time.time() - T0), 's')
from collections import Counter
for ob in ('s17', 'p4'): print(ob, Counter((x['telescope'], x['instrument'], x['proc_type'], str(x['dateobs_center'])[:4]) for q in S if q['object'] == ob for x in q['rows'] if x['prod_type'] == 'image' and x['proc_type'] in ('raw', 'instcal') and ob == 'p4').most_common(30))
