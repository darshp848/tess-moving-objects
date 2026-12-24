"""One exposure per run: every archive file of it (any type), and every chip row of the archive at the predicted place with that time.
usage: arch_chip2.py <time> <ra> <dec>. Queries only."""
import json, sys, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8'); t, ra, de = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); y = t[:4]
A = 'https://astroarchive.noirlab.edu/api/'; H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}
def get(u, d=None):
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=22).read())
    except Exception as e: return f"{type(e).__name__} {e} {e.read()[:200] if hasattr(e, 'read') else ''}"
f = get(A + 'adv_search/find/?limit=4000', {'outfields': ['archive_filename', 'md5sum', 'release_date', 'filesize', 'proc_type', 'prod_type', 'dateobs_center', 'ra_center', 'dec_center'],
        'search': [['instrument', 'decam'], ['ra_center', ra - 1.4, ra + 1.4], ['dec_center', de - 1.3, de + 1.3], ['dateobs_center', f'{y}-01-01', f'{int(y) + 1}-01-01']]})
print('##', t, f if isinstance(f, str) else f'{len(f) - 1} rows'); md = {}
if not isinstance(f, str):
    for x in f[1:]:
        if (x['dateobs_center'] or '')[:19] == t: md[x['md5sum']] = x; print('  ', x['proc_type'], x['prod_type'], x['archive_filename'].split('/')[-1], x['md5sum'], 'public', str(x['release_date'])[:10], round((x['filesize'] or 0) / 1e6), 'MB')
v = get(A + 'sia/vohdu?' + urllib.parse.urlencode({'POS': f'{ra:.5f},{de:.5f}', 'SIZE': '0.005', 'VERB': 3, 'instrument': 'decam', 'limit': 4000, 'format': 'json'}))
if isinstance(v, str): print('   chips:', v)
else:
    r = [x for x in v if isinstance(x, dict) and x.get('md5sum') in md]; print('   chip rows at the place:', len(v) - 1, '; of this exposure:', [(md[x['md5sum']]['proc_type'], md[x['md5sum']]['prod_type'], x.get('hdu_idx')) for x in r])
    if not r and len(v) > 1: print('   keys', sorted(v[-1])[:30], '; dates', sorted({str(x.get('dateobs_center') or x.get('date_obs') or x.get('dateobs_min'))[:10] for x in v[1:]})[:20])
