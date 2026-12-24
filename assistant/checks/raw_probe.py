"""Which HDU of the three raw July 2018 files holds the place? Reads headers through the archive's header page, no pixels."""
import json, re, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'
def call(u, d=None): return urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=50).read(30_000_000)
r = json.loads(call(API + 'adv_search/find/?limit=50', {'outfields': ['md5sum', 'archive_filename'], 'search': [['instrument', 'decam'], ['caldat', '2018-07-12', '2018-07-12'], ['proc_type', 'raw'], ['ra_center', 213.6, 216.4], ['dec_center', -29.3, -26.8]]}))[1:]
r.sort(key=lambda x: x['archive_filename']); json.dump(r, open('raw_files.json', 'w'), indent=1); print([(x['archive_filename'].split('/')[-1], x['md5sum']) for x in r])
for path in ('header/{}/', 'header/{}/?format=json'):
    try:
        t0 = time.time(); B = call(API + path.format(r[0]['md5sum'])).decode('utf-8', 'replace'); open('raw_header.txt', 'w', encoding='utf-8').write(B)
        print(path, len(B), 'characters', f'{time.time() - t0:.0f} s', 'CCDNUM x', len(re.findall('CCDNUM', B)), 'CRVAL1 x', len(re.findall('CRVAL1', B))); print(B[:300].replace('\n', ' ')); break
    except Exception as e: print(path, type(e).__name__, str(e)[:150])
