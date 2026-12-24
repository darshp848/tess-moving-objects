"""Exposure start, middle and end of the 11 DECam images from NOIRLab's public archive service (metadata only).
Search by calendar day and pointing, then keep the exposures around each time in the record."""
import json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); U = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=400'
E = [('170316_070319 z', '2017-03-16T07:02:30.8', 194.731, 24.709), ('170329_051349 g', '2017-03-29T05:12:59.2', 194.479, 24.828), ('170329_051504 r', '2017-03-29T05:14:13.6', 194.479, 24.828), ('170522_013310 g', '2017-05-22T01:32:16.4', 193.511, 24.932),
     ('180214_080406 r', '2018-02-14T08:05:07.3', 196.554, 23.804), ('180314_062626 r', '2018-03-14T06:27:24.1', 196.140, 24.144), ('180314_062753 g', '2018-03-14T06:30:19.1', 196.140, 24.144), ('210220_090216 i', '2021-02-20T09:03:31.1', 200.538, 22.167),
     ('210601_010217 i', '2021-06-01T01:05:27.8', 198.801, 22.697), ('210601_010557 i', '2021-06-01T01:09:07.7', 198.801, 22.697), ('240401_041621 i', '2024-04-01T04:17:06', 203.933, 20.771)]


def ask(k):
    day, ra, de = k; d = datetime.fromisoformat(day)
    q = {'outfields': ['original_filename', 'proc_type', 'ifilter', 'exposure', 'dateobs_min', 'dateobs_center', 'dateobs_max', 'proposal', 'ra_center', 'dec_center'],
         'search': [['instrument', 'decam'], ['proc_type', 'raw'], ['dateobs_center', day, (d + timedelta(days=1)).strftime('%Y-%m-%d')], ['ra_center', ra - 1.6, ra + 1.6], ['dec_center', de - 1.4, de + 1.4]]}
    try: return k, json.loads(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(q).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}), timeout=30).read())
    except urllib.error.HTTPError as e: return k, 'HTTP %d %s' % (e.code, e.read()[:300])
    except Exception as e: return k, f'{type(e).__name__} {e}'


K = sorted({(t[:10], ra, de) for _, t, ra, de in E}); K = K[:1] if len(sys.argv) > 1 else K
with ThreadPoolExecutor(3) as ex: R = dict(ex.map(ask, K))
for n, t, ra, de in E:
    r = R.get((t[:10], ra, de))
    if r is None: continue
    print(n, '  record says', t)
    if isinstance(r, str): print('    ', r); continue
    T = datetime.fromisoformat(t); f = lambda s: datetime.fromisoformat(s.replace('Z', '').split('+')[0]); rows = [x for x in r[1:] if x.get('dateobs_center')]
    for x in sorted(rows, key=lambda x: abs((f(x['dateobs_center']) - T).total_seconds()))[:3]: print(f"      {(f(x['dateobs_center']) - T).total_seconds():+8.1f} s  {x['ifilter'][:2]} {x['exposure']} s  start {x['dateobs_min']}  middle {x['dateobs_center']}  end {x['dateobs_max']}  {x['proposal']}  {x['original_filename'][-40:]}  RA {x['ra_center']} Dec {x['dec_center']}")
