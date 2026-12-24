"""LCO frames that hold the predicted place (list only). python lcolist.py ORBIT.json OUT.json"""
import sys, json, time, requests, numpy as np, eph, collections
from astropy.time import Time; from matplotlib.path import Path; from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); t0, t1 = 2456658.5, 2461399.; F = eph.integrate(np.array(o['state']), o['epoch'], t0 - 40, t1 + 40); G = np.arange(t0, t1, 20.); st = collections.Counter()
def at(j): return (np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), 'W84'))
def one(g):
    r, d = at(np.linspace(g, g + 20, 9)); b = (r.min() - .01, r.max() + .01, d.min() - .01, d.max() + .01); iso = lambda v: Time(v, format='jd').isot[:19]; L = []; off = 0
    while True:
        for k in range(4):
            try: z = requests.get('https://archive-api.lco.global/frames/', params=dict(intersects=f'POLYGON(({b[0]:.4f} {b[2]:.4f},{b[1]:.4f} {b[2]:.4f},{b[1]:.4f} {b[3]:.4f},{b[0]:.4f} {b[3]:.4f},{b[0]:.4f} {b[2]:.4f}))', start=iso(g), end=iso(g + 20), limit=100, offset=off, configuration_type='EXPOSE'), timeout=60); s = z.status_code
            except requests.RequestException as e: s = type(e).__name__
            if s == 200: break
            time.sleep(2 + 2 * k)
        st[str(s)] += 1
        if s != 200: return L
        v = z.json()['results']; L += v; off += 100
        if len(v) < 100 or off > 1500: return L
with ThreadPoolExecutor(4) as ex: A = {v['basename']: v for q in ex.map(one, G) for v in q}
K = []
for v in A.values():
    j = Time(v['observation_date'].rstrip('Z')).jd + float(v['exposure_time'] or 0) / 172800; r, d = (float(x[0]) for x in at(j)); a = v.get('area')
    if a and Path(np.array(a['coordinates'][0])).contains_point((r, d)): K.append(dict(name=v['basename'], jd=j, exp=v['exposure_time'], filt=v['primary_optical_element'], inst=v['instrument_id'], tel=v['telescope_id'], site=v['site_id'], level=v['reduction_level'], public=v['public_date'], obj=v['target_name'], ra=r, dec=d, url=v['url'][:0]))
print(dict(st), 'listed', len(A), 'hold the place', len(K)); c = collections.Counter((k['tel'], k['inst'], Time(k['jd'], format='jd').iso[:10], k['filt'], k['exp'], k['level'], k['obj'], k['public'][:10]) for k in K); [print(a, b) for a, b in sorted(c.items(), key=lambda t: t[0][2])[:40]]; json.dump(K, open(sys.argv[2], 'w'), indent=0)
