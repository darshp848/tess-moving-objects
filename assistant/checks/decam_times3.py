"""Exposure times of the images the first search missed: whole nights by day, no pointing cut in the query, raw or calibrated."""
import json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); U = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=4000'
E = [('2017-03-29T05:12:05.2', 'g', 108), ('2017-03-29T05:13:50.6', 'r', 46), ('2017-05-22T01:31:06.9', 'g', 139), ('2018-03-14T06:26:55.1', 'r', 58), ('2018-03-14T06:29:06.1', 'g', 146), ('2021-06-01T01:03:52.8', 'i', 190), ('2021-06-01T01:07:32.7', 'i', 190), ('2024-04-01T04:17:06.0', 'i', 90)]


def ask(day):
    d = datetime.fromisoformat(day); q = {'outfields': ['original_filename', 'proc_type', 'ifilter', 'exposure', 'dateobs_min', 'dateobs_center', 'dateobs_max', 'proposal', 'ra_center', 'dec_center'],
                                          'search': [['instrument', 'decam'], ['prod_type', 'image'], ['dateobs_center', (d - timedelta(days=1)).strftime('%Y-%m-%d'), (d + timedelta(days=1)).strftime('%Y-%m-%d')]]}
    try: return day, json.loads(urllib.request.urlopen(urllib.request.Request(U, data=json.dumps(q).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}), timeout=40).read())
    except urllib.error.HTTPError as e: return day, 'HTTP %d %s' % (e.code, e.read()[:300])
    except Exception as e: return day, f'{type(e).__name__} {e}'


with ThreadPoolExecutor(3) as ex: R = dict(ex.map(ask, sorted({t[:10] for t, *_ in E})))
f = lambda s: datetime.fromisoformat(s.replace('Z', '').split('+')[0])
for t, b, s in E:
    r = R[t[:10]]; print(t, b, s, 's :', r if isinstance(r, str) else f'{len(r) - 1} rows')
    if isinstance(r, str): continue
    rows = [x for x in r[1:] if x.get('dateobs_center')]
    for x in sorted(rows, key=lambda x: abs((f(x['dateobs_center']) - f(t)).total_seconds()))[:1]: print(f"      off by {(f(x['dateobs_center']) - f(t)).total_seconds():+.2f} s  {x['ifilter'][:2]} {x['exposure']} s  middle {x['dateobs_center']}  {x['proposal']}  {x['proc_type']} {x['original_filename'][-36:]}  RA {x['ra_center']} Dec {x['dec_center']}")
