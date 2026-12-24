"""Observer names, programme and exact times of the 11 exposures from NOIRLab's archive headers, and the MPC's allowed field values."""
import html, json, re, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); A = 'https://astroarchive.noirlab.edu/api/'; UA = {'User-Agent': 'python-urllib'}
J = json.load(open('peak3_v2.json')); W = [o for o in J['observations'] if o['obscode'] == 'W84']; f = lambda s: datetime.fromisoformat(s.replace('Z', '').split('+')[0])


def get(u, data=None): return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={**UA, **({'Content-Type': 'application/json'} if data else {})}), timeout=35).read().decode('utf-8', 'replace')


def one(o):
    t = f(o['utc_mid']); q = {'outfields': ['md5sum', 'original_filename', 'proc_type', 'ifilter', 'exposure', 'dateobs_center', 'proposal'],
                              'search': [['instrument', 'decam'], ['prod_type', 'image'], ['exposure', o['exptime_s'] - .5, o['exptime_s'] + .5], ['dateobs_center', (t - timedelta(days=1)).strftime('%Y-%m-%d'), (t + timedelta(days=1)).strftime('%Y-%m-%d')]]}
    try:
        r = [x for x in json.loads(get(A + 'adv_search/find/?limit=3000', json.dumps(q).encode()))[1:] if x.get('dateobs_center') and abs((f(x['dateobs_center']) - t).total_seconds()) < 1]
        if not r: return o['image'], None, 'no row'
        x = sorted(r, key=lambda x: x['proc_type'] != 'raw')[0]; h = get(A + f"header/{x['md5sum']}/"); h = html.unescape(re.sub(r'<[^>]+>', '\n', h))
        g = {k: (re.search(k + r"\s*[=:]\s*'?([^'/\n]*)", h) or [None, '?'])[1].strip() for k in ('OBSERVER', 'PROPOSER', 'EXPNUM', 'DTPI', 'AIRMASS')}; return o['image'], x, g
    except urllib.error.HTTPError as e: return o['image'], None, f'HTTP {e.code} {e.read()[:150]}'
    except Exception as e: return o['image'], None, f'{type(e).__name__} {e}'


def values():
    t = get('https://docs.minorplanetcenter.net/mpc-ops-docs/observations/valid-ades-values/'); t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?i)</(p|li|h\d|tr|div)>', '\n', re.sub(r'(?is)<(script|style|nav).*?</\1>', ' ', t))))
    return [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n') if re.search(r'Gaia|Legacy|DECaLS|\bDES\b|SkyMapper|\bZ\b|\bK\b.*stack|[Ss]tack|non-survey|ATLAS2|^\s*[griz]\s', x)]


with ThreadPoolExecutor(4) as ex: v = ex.submit(values); R = list(ex.map(one, W)); V = v.result()
for n, x, g in R: print(n, x and (x['dateobs_center'], x['proposal'], x['proc_type'], x['original_filename'][-22:]), g)
json.dump([[n, x, g] for n, x, g in R], open('obs_names.json', 'w')); print('\nMPC values:'); [print(' ', x[:200]) for x in V[:45]]
