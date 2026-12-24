"""For the unused DECam exposures: predicted place of signal 3, public or not, and whether the place lies on a chip (archive's list of
chips by position). Queries only, no image is downloaded."""
import json, math, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); S = r'.'
s = open(S + r'\arch_search.py', encoding='utf-8').read(); exec(s[:s.index("API = 'https")])                 # places, orbit, at()
A = 'https://astroarchive.noirlab.edu/api/'; H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}
get = lambda u, d=None: json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=40).read())
res = sorted((jd(U(o['utc_mid'])), (o['ra_deg'] - places(D, jd(U(o['utc_mid'])))[0][0]) * math.cos(math.radians(o['dec_deg'])), o['dec_deg'] - places(D, jd(U(o['utc_mid'])))[1][0]) for o in J['observations'] if o['obscode'] == 'W84')
print('offset measured minus path, arcsec:', [(round(r[0] - 2457828), round(r[1] * 3600), round(r[2] * 3600)) for r in res])
T = ['2015-04-11T04:00:32', '2016-02-29T07:03:31', '2017-03-28T05:12:33', '2017-03-29T05:06:26', '2018-02-13T07:54:06', '2023-05-09T01:58:50', '2024-04-01T04:17:06', '2025-06-01T03:22:38', '2025-06-01T03:28:43']


def one(t):
    k = jd(U(t)); ra, de = at(U(t)); i = min(range(len(res)), key=lambda q: abs(res[q][0] - k)); de += res[i][2]; ra += res[i][1] / math.cos(math.radians(de)); out = [t, round(ra, 4), round(de, 4)]
    try:
        day = t[:10]; nxt = datetime.fromordinal(datetime.fromisoformat(day).toordinal() + 1).strftime('%Y-%m-%d')
        f = get(A + 'adv_search/find/?limit=400', {'outfields': ['archive_filename', 'md5sum', 'release_date', 'filesize', 'proc_type', 'prod_type', 'dateobs_center', 'ra_center', 'dec_center', 'ifilter', 'exposure'],
                'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['ra_center', ra - 1.4, ra + 1.4], ['dec_center', de - 1.3, de + 1.3], ['dateobs_center', day, nxt]]})[1:]
        f = [x for x in f if x['dateobs_center'][:19] == t]; out += [(x['prod_type'], x['archive_filename'].split('/')[-1], x['md5sum'], str(x['release_date'])[:10], round((x['filesize'] or 0) / 1e6), 'MB') for x in f if x['prod_type'] == 'image']
    except Exception as e: out.append(f'files: {type(e).__name__} {e}')
    try:
        v = get(A + 'sia/vohdu?' + urllib.parse.urlencode({'POS': f'{ra:.5f},{de:.5f}', 'SIZE': '0.01', 'VERB': 3, 'instrument': 'decam', 'obs_type': 'object', 'proc_type': 'instcal', 'prod_type': 'image', 'limit': 3000, 'format': 'json'}))
        md = {o[2] for o in out if isinstance(o, tuple)}; rows = [x for x in v if isinstance(x, dict) and x.get('md5sum') in md]; out.append(('chips at the place in this image', len(rows), [x.get('hdu_idx') for x in rows], 'all images there', len(v) - 1))
    except Exception as e: out.append(f"chips: {type(e).__name__} {e} {e.read()[:160] if hasattr(e, 'read') else ''}")
    return out


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, T): print(*r, sep='\n     ')
