"""Keck images near the path (list only, KOA). python koalist.py ORBIT.json"""
import sys, json, requests, numpy as np, eph, collections, io, csv, time; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); F = eph.integrate(np.array(o['state']), o['epoch'], 2451500, 2461420); G = np.arange(2451545., 2461399., 20.); at = lambda j: [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), '568')]
def q(s):
    for k in range(4):
        try:
            z = requests.get('https://koa.ipac.caltech.edu/TAP/sync', params=dict(query=s, format='csv'), timeout=90)
            if z.ok: return z.text
            e = z.text[:160]
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(1 + k)
    return 'ERR ' + e
Y = [(a, a + 365) for a in range(2451545, 2461399, 365)]
for t in ('koa_lris', 'koa_deimos', 'koa_esi', 'koa_nirc2', 'koa_mosfire', 'koa_nirspec'):
    def one(y):
        r, d = at(np.arange(y[0] - 5, y[1] + 6, 10.)); r = np.unwrap(np.radians(r)); a0, d0 = np.degrees(r.mean()) % 360, d.mean(); w = float(np.hypot((np.degrees(r) - np.degrees(r.mean())) * np.cos(np.radians(d0)), d - d0).max()) + .4; s = q(f"select koaid,koaimtyp,date_obs,ut,elaptime,ra,dec from {t} where contains(point('J2000',ra,dec),circle('J2000',{a0:.3f},{d0:.3f},{w:.2f}))=1"); return s if s.startswith('ERR') else list(csv.DictReader(io.StringIO(s)))
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, Y))
    bad = [r for r in R if isinstance(r, str)]; L = [v for r in R if not isinstance(r, str) for v in r]; K = []
    for v in L:
        try: j = Time(v['date_obs'][:10] + 'T' + v['ut']).jd; r, d = (float(x[0]) for x in at(j)); s = np.hypot((float(v['ra']) - r) * np.cos(np.radians(d)), float(v['dec']) - d)
        except Exception: continue
        if s < .09: K.append((v['koaid'], v['koaimtyp'], v['date_obs'][:10], v['elaptime'], round(s, 3)))
    print(t, 'years', len(Y), 'failed', len(bad), bad[:1], 'frames in the box', len(L), 'near the place', len(K), sorted({(k[2], k[1], round(k[4], 2)) for k in K}, key=lambda z: z[2])[:14], flush=True)
