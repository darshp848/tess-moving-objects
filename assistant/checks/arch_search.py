"""Which archive exposures (NOIRLab) could hold signal 3? Predicted place from its orbit (two-body, checked against the measured
positions), then a box query for each half year. Only lists exposures; no image is downloaded. Results are saved as they come."""
import json, math, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
S = r'.'
src = open(S + r'\sky_check2.py', encoding='utf-8').read(); a = src.index('def places('); exec(src[a:src.index('def narrow(q)')])
J = json.load(open(S + r'\peak3_v2.json')); O = J['orbit']; El = O['elements']; jd = lambda t: t.timestamp() / 86400 + 2440587.5
U = lambda s: datetime.fromisoformat(s.replace('Z', '').split('+')[0] + '+00:00')
cE = (1 - El['r'] / El['a']) / El['e']; best = None
for sg in (1, -1):
    E = sg * math.acos(cE); ma = math.degrees(E - El['e'] * math.sin(E)); D = [['x', O['epoch_jd_tdb'], El['e'], El['a'], El['i'], El['node'], El['peri'], ma]]; d = []
    for o in J['observations']:
        ra, de, *_ = places(D, jd(U(o['utc_mid']))); d.append(math.hypot((ra[0] - o['ra_deg']) * math.cos(math.radians(de[0])), de[0] - o['dec_deg']))
    if best is None or max(d) < best[0]: best = (max(d), D)
print('largest miss of the two-body path at the 13 measured places:', round(best[0], 4), 'deg'); D = best[1]; at = lambda t: tuple(float(v[0]) for v in places(D, jd(t))[:2])
API = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=5000'


def ask(p):
    a, b = p; pts = [at(a + (b - a) * f / 8) for f in range(9)]; ra = [q[0] for q in pts]; de = [q[1] for q in pts]
    q = {'outfields': ['original_filename', 'instrument', 'proc_type', 'prod_type', 'ifilter', 'exposure', 'dateobs_center', 'proposal', 'ra_center', 'dec_center', 'md5sum'],
         'search': [['obs_type', 'object'], ['ra_center', min(ra) - 1.3, max(ra) + 1.3], ['dec_center', min(de) - 1.2, max(de) + 1.2], ['dateobs_center', a.strftime('%Y-%m-%d'), b.strftime('%Y-%m-%d')]]}
    try: return p, json.loads(urllib.request.urlopen(urllib.request.Request(API, data=json.dumps(q).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}), timeout=45).read())
    except Exception as e: return p, f"{type(e).__name__} {e} {e.read()[:200] if hasattr(e, 'read') else ''}"


utc = lambda y, m: datetime.fromisoformat(f'{y}-{m:02d}-01T00:00:00+00:00'); P = [(utc(y, 1), utc(y, 8)) for y in range(2013, 2027)]; hit = {}; bad = []
with ThreadPoolExecutor(3) as ex:
    for j in as_completed([ex.submit(ask, p) for p in P]):
        p, r = j.result()
        if isinstance(r, str): bad.append(p[0].year); print(p[0].year, r[:260]); continue
        n = 0
        for x in r[1:]:
            if not x.get('dateobs_center') or x.get('ra_center') is None: continue
            t = U(x['dateobs_center']); ra, de = at(t); dx = (ra - x['ra_center']) * math.cos(math.radians(de)); dy = de - x['dec_center']
            if math.hypot(dx, dy) > 1.15: continue
            k = (x['instrument'], x['dateobs_center'][:19]); h = hit.setdefault(k, {'f': (x['ifilter'] or '')[:12], 's': x['exposure'], 'p': x['proposal'], 'dx': round(dx, 3), 'dy': round(dy, 3), 'types': [], 'files': {}}); n += 1
            h['types'].append(x['proc_type']); h['files'][x['proc_type'] + ':' + x['prod_type']] = [x['original_filename'][-32:], x['md5sum']]
        print(p[0].year, len(r) - 1, 'rows,', n, 'near the path;', round(time.time() - T0), 's'); json.dump({'|'.join(k): v for k, v in hit.items()}, open(S + r'\arch_hits.json', 'w'), indent=0)
print('failed years:', sorted(bad)); used = [U(o['utc_mid']) for o in J['observations'] if o['obscode'] == 'W84']
for k in sorted(hit, key=lambda k: k[1]):
    h = hit[k]; m = any(abs((U(k[1]) - u).total_seconds()) < 5 for u in used); print('USED' if m else '    ', k[1], k[0], h['f'][:3], h['s'], 's', h['p'], 'offset', h['dx'], h['dy'], '/'.join(sorted(set(h['types']))))
