"""Is the place of the object covered in the Pan-STARRS exposures that should show it but do not? All detections of the field within 3 arcmin are
asked once per night; stars seen in the sister exposures of any night tell which stars SHOULD be there; a hole shows as missing stars."""
import json, math, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
def ask(ra, de, r, table='detections', cols=('ra', 'dec', 'obsTime', 'filterID', 'psfFlux', 'psfFluxErr'), **kw):
    q = [('ra', f'{ra:.6f}'), ('dec', f'{de:.6f}'), ('radius', str(r)), ('pagesize', '20000'), ('format', 'json'), *kw.items()] + ([('columns', '[' + ','.join(cols) + ']')] if cols else [])
    u = f'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/{table}.json?' + urllib.parse.urlencode(q)
    try: R = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=50).read())
    except urllib.error.HTTPError as e: print('HTTP', e.code, e.read()[:300]); return None
    d = R['data']; return d if not d or isinstance(d[0], dict) else [dict(zip([c['name'] for c in R['info']], x)) for x in d]
P = json.load(open('s17_ps1.json'))
for m, f in ((55447.3030, 'r'), (55447.3152, 'r'), (55812.3268, 'i')):
    o = min((x for x in P if x['filt'] == f), key=lambda x: abs(x['mjd'] - m)); ra, de = o['place']; D = ask(ra, de, .05)
    if D is None: break
    t = np.array([x['obsTime'] for x in D]); X = np.array([[(x['ra'] - ra) * math.cos(math.radians(de)) * 3600, (x['dec'] - de) * 3600] for x in D]); sn = np.array([x['psfFlux'] / x['psfFluxErr'] if x['psfFluxErr'] else 0 for x in D]); fl = np.array([x['psfFlux'] for x in D])
    here = abs(t - o['mjd']) < 3e-4; other = ~here; cl = []                       # stars = places seen on 4 or more other exposures, bright enough
    for i in np.argsort(-sn * other):
        if not other[i] or sn[i] < 15: break
        if any(np.hypot(*(X[i] - c[0])) < 1 for c in cl): continue
        k = other & (np.hypot(*(X - X[i]).T) < 1)
        if len(np.unique(np.round(t[k], 4))) >= 4: cl.append((X[i], float(np.median(fl[k]))))
    S = np.array([c[0] for c in cl]) if cl else np.zeros((0, 2)); F = np.array([c[1] for c in cl]); got = np.array([bool((here & (np.hypot(*(X - s).T) < 1)).any()) for s in S]) if len(S) else np.array([], bool); r = np.hypot(*S.T) if len(S) else np.array([])
    k = np.argsort(r); print(f"{o['mjd']:.4f} {f}: {len(D)} detections of {len(np.unique(np.round(t, 4)))} exposures in 3 arcmin; {here.sum()} in this one; {len(S)} steady stars, {got.sum()} of them seen here")
    print('    nearest stars (E, N, distance, seen here):', [(round(float(S[i][0])), round(float(S[i][1])), round(float(r[i])), 'yes' if got[i] else 'NO') for i in k[:14]])
print('seconds', round(time.time() - T0))
