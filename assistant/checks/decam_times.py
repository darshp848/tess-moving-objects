"""Exposure start, middle and end of the 11 DECam images from NOIRLab's public archive service (metadata only, one small query each)."""
import json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); U = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=20'
E = {'170316_070319 z': '2017-03-16T07:02:30.8', '170329_051349 g': '2017-03-29T05:12:59.2', '170329_051504 r': '2017-03-29T05:14:13.6', '170522_013310 g': '2017-05-22T01:32:16.4', '180214_080406 r': '2018-02-14T08:05:07.3', '180314_062626 r': '2018-03-14T06:27:24.1',
     '180314_062753 g': '2018-03-14T06:30:19.1', '210220_090216 i': '2021-02-20T09:03:31.1', '210601_010217 i': '2021-06-01T01:05:27.8', '210601_010557 i': '2021-06-01T01:09:07.7', '240401_041621 i': '2024-04-01T04:17:51'}


def ask(it):
    n, t = it; t = datetime.fromisoformat(t); q = {'outfields': ['original_filename', 'ifilter', 'exposure', 'dateobs_min', 'dateobs_center', 'dateobs_max', 'proposal', 'ra_center', 'dec_center'],
                                                   'search': [['instrument', 'decam'], ['proc_type', 'raw'], ['obs_type', 'object'], ['dateobs_min', (t - timedelta(seconds=260)).isoformat(), (t + timedelta(seconds=60)).isoformat()]]}
    try: return n, json.loads(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(q).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}), timeout=30).read())
    except urllib.error.HTTPError as e: return n, 'HTTP %d %s' % (e.code, e.read()[:300])
    except Exception as e: return n, f'{type(e).__name__} {e}'


with ThreadPoolExecutor(3) as ex: R = list(ex.map(ask, E.items()))
for n, r in R:
    print(n, '  record says', E[n])
    if isinstance(r, str): print('    ', r); continue
    for x in r[1:]: print('    ', x.get('original_filename', '')[-34:], x.get('ifilter', '')[:3], x.get('exposure'), 's', x.get('dateobs_min'), '|', x.get('dateobs_center'), '|', x.get('dateobs_max'), x.get('proposal'))
