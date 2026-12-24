"""Run the 78 list queries of session A (lists of images only, no pixels), S17 2019-2026 first, three at a time. Saves the raw answers in the
order of the query file; a query that failed keeps its error text. Can be run again: finished ones are kept."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); OUT = 'noirlab_lists.json'
Q = json.load(open('noirlab_queries.json'))['queries']; U = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=2000&sort=dateobs_center'
R = json.load(open(OUT)) if os.path.exists(OUT) else [None] * len(Q)
def one(i):
    if isinstance(R[i], list): return i, R[i]
    for k in (1, 2):
        try: return i, json.loads(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(Q[i]['body']).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}), timeout=60).read())
        except Exception as e: err = f"{type(e).__name__} {str(e)[:120]} {e.read()[:200] if hasattr(e, 'read') else ''}"
    return i, {'error': err}
order = list(range(14, 30)) + list(range(30, len(Q))) + list(range(14))
with ThreadPoolExecutor(3) as ex:
    for i, r in ex.map(one, order):
        R[i] = r; json.dump(R, open(OUT, 'w'))
ok = [i for i in range(len(Q)) if isinstance(R[i], list)]; print(len(ok), 'of', len(Q), 'answered;', round(time.time() - T0), 's;', os.path.getsize(OUT) // 1000, 'kB')
for ob in ('s17', 'p4'):
    k = [i for i in ok if Q[i]['object'] == ob]; rows = [x for i in k for x in R[i][1:]]
    print(ob, len(k), 'queries,', len(rows), 'files,', len({x['archive_filename'].split('/')[-1][:17] for x in rows}), 'exposures; full answers cut at 2000:', [i for i in k if len(R[i]) >= 2000], '; telescopes', sorted({(x['telescope'], x['instrument']) for x in rows}))
print('errors:', [(i, R[i]['error'][:100]) for i in range(len(Q)) if isinstance(R[i], dict)][:5])
