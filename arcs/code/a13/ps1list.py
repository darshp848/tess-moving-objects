"""Pan-STARRS single warps that hold the predicted place of A13 (public DR2 set), with a rough 5-sigma limit. Output $W/ps1.json"""
import csv, json, os, time, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time
P = [p for p in csv.DictReader(open('/home/user/tess-moving-objects/arcs/work/A13_path.csv')) if '2009-06' < p['utc'] < '2015-03']; m = Time([p['utc'] for p in P]).mjd
def q(i):
    p = P[i]
    for k in range(4):
        try: t = urllib.request.urlopen(f"https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={p['ra']}&dec={p['dec']}&type=warp", timeout=60).read().decode(); break
        except Exception as e: t = ''; time.sleep(5*2**k)
    L = t.splitlines(); h = L[0].split() if L else []
    return i, bool(L), [dict(zip(h, l.split())) for l in L[1:]]
S = {}; bad = 0; nz = {}
with ThreadPoolExecutor(3) as ex:
    for i, ok, L in ex.map(q, range(0, len(P), 5)):
        bad += not ok
        for r in L:
            if abs(float(r['mjd'])-m[i]) <= 3: S[r['shortname']] = dict(r, near=P[i]['utc'], ra_obj=float(np.interp(float(r['mjd']), m, [float(p['ra']) for p in P])), dec_obj=float(np.interp(float(r['mjd']), m, [float(p['dec']) for p in P])), dmag=float(P[i]['dmag']))
        if i % 200 == 0: print(P[i]['utc'], len(S), 'bad', bad, flush=True)
D = dict(g=22.0, r=21.8, i=21.5, z=20.9, y=19.7); M = dict(g=23.05, r=22.46, i=22.2, z=22.02, y=21.9)   # single-exposure 5 sigma: Chambers et al. 2016, Table 11
for r in S.values(): b = r['filter']; r['mag'] = M[b]+r['dmag']; r['esn'] = 5*10**(.4*(D[b]-r['mag']))
json.dump(sorted(S.values(), key=lambda r: -r['esn']), open(os.environ['W']+'ps1.json', 'w'), indent=0)
from collections import Counter
print(len(S), 'warps; failed queries', bad, Counter((r['filter'], Time(float(r['mjd']), format='mjd').isot[:4]) for r in S.values()), 'best', max(r['esn'] for r in S.values()) if S else None)
