"""Step 1: file ids and exact times of the 11 exposures (saved). Step 2 (argument 'head'): observer names from their headers."""
import html, json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); A = 'https://astroarchive.noirlab.edu/api/'
W = [o for o in json.load(open('peak3_v2.json'))['observations'] if o['obscode'] == 'W84']; f = lambda s: datetime.fromisoformat(s.replace('Z', '').split('+')[0])


def get(u, data=None, n=None): return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={'User-Agent': 'python-urllib', **({'Content-Type': 'application/json'} if data else {})}), timeout=22).read(n).decode('utf-8', 'replace')


def find(o):
    t = f(o['utc_mid']); q = {'outfields': ['md5sum', 'original_filename', 'proc_type', 'ifilter', 'exposure', 'dateobs_center', 'proposal'],
                              'search': [['instrument', 'decam'], ['prod_type', 'image'], ['exposure', o['exptime_s'] - .5, o['exptime_s'] + .5], ['dateobs_center', (t - timedelta(days=1)).strftime('%Y-%m-%d'), (t + timedelta(days=1)).strftime('%Y-%m-%d')]]}
    r = [x for x in json.loads(get(A + 'adv_search/find/?limit=2500', json.dumps(q).encode()))[1:] if x.get('dateobs_center') and abs((f(x['dateobs_center']) - t).total_seconds()) < 1]
    return sorted(r, key=lambda x: ('raw', 'instcal').index(x['proc_type']) if x['proc_type'] in ('raw', 'instcal') else 9)[0] if r else None


def head(x):
    h = html.unescape(re.sub(r'<[^>]+>', '\n', get(A + f"header/{x['md5sum']}/", n=400000))); return {k: (re.search(r'\b' + k + r"\b\W{1,40}([A-Za-z][^'\n/\"]*)", h) or [0, '?'])[1].strip()[:120] for k in ('OBSERVER', 'PROPOSER')}


if len(sys.argv) < 2:
    out = {}
    with ThreadPoolExecutor(4) as ex:
        J = {ex.submit(find, o): o['image'] for o in W}
        for j in as_completed(J):
            try: out[J[j]] = j.result()
            except Exception as e: print(J[j], type(e).__name__, e); continue
            x = out[J[j]]; print(f'{time.time() - T0:4.0f} s', J[j], x and (x['dateobs_center'], x['exposure'], x['proposal'], x['proc_type'], x['original_filename'][-22:]))
    json.dump(out, open('decam_ids.json', 'w'))
else:
    I = json.load(open('decam_ids.json')); N = json.load(open('decam_names.json')) if sys.argv[1] == 'more' else {}
    with ThreadPoolExecutor(4) as ex:
        J = {ex.submit(head, x): n for n, x in I.items() if x and n not in N}
        for j in as_completed(J):
            try: N[J[j]] = j.result(); print(f'{time.time() - T0:4.0f} s', J[j], N[J[j]])
            except Exception as e: print(f'{time.time() - T0:4.0f} s', J[j], type(e).__name__, str(e)[:100])
    json.dump(N, open('decam_names.json', 'w'))
