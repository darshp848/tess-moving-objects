"""Is DECam image c4d_250716_002326 public, and does it hold signal 3's place? Archive queries only, one after the other."""
import json, math, sys, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8'); A = 'https://astroarchive.noirlab.edu/api/'; H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}
def get(u, d=None):
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=24).read())
    except Exception as e: return f"{type(e).__name__} {e} {e.read()[:200] if hasattr(e, 'read') else ''}"
ra, de = 203.90714, 19.85698
f = get(A + 'adv_search/find/?limit=3000', {'outfields': ['archive_filename', 'md5sum', 'release_date', 'filesize', 'proc_type', 'prod_type', 'dateobs_center', 'ra_center', 'dec_center', 'ifilter', 'exposure', 'proposal'],
        'search': [['instrument', 'decam'], ['dateobs_center', '2025-07-15', '2025-07-17'], ['ra_center', ra - 2, ra + 2], ['dec_center', de - 2, de + 2]]})
print(f if isinstance(f, str) else f'{len(f) - 1} rows within 2 deg')
if not isinstance(f, str):
    for x in sorted(f[1:], key=lambda x: str(x['dateobs_center'])):
        if x['prod_type'] == 'image' and x['proc_type'] in ('raw', 'instcal'): print('  ', x['dateobs_center'], (x['ifilter'] or '')[:2], x['exposure'], x['proc_type'], x['archive_filename'].split('/')[-1], 'public from', str(x['release_date'])[:10], x['proposal'], 'offset', round((ra - x['ra_center']) * math.cos(math.radians(de)), 3), round(de - x['dec_center'], 3), x['md5sum'])
v = get(A + 'sia/vohdu?' + urllib.parse.urlencode({'POS': f'{ra},{de}', 'SIZE': '0.002', 'VERB': 3, 'instrument': 'decam', 'limit': 3000, 'format': 'json'}))
print('chips:', v if isinstance(v, str) else [(x['archive_filename'].split('/')[-1], x['hdu_idx'], x['ra_center'], x['dec_center']) for x in v if isinstance(x, dict) and '_2507' in str(x.get('archive_filename'))][:6])
