"""Is the time label of a Mt Lemmon / Bok night right? Bright known asteroids (V 16 to 19.3) must be at their SkyBoT places in the first and the last image. No look at our objects.
python css_ok.py NAME k n"""
import sys, json, os, time, numpy as np, requests, css; from astropy.time import Time; from astropy.coordinates import SkyCoord; from catch_geo import inside
R = '../../results/archive/'; nm, k0, n0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); C = {v['product']: v for v in json.load(open(R + f'{nm}_catch.json'))['images']}; N = {}
for v in C.values():
    if v['edge_arcsec'] > 12: N.setdefault((int(v['jd_mid'] - .2), v['source'], '' if v['source'] == 'spacewatch' else v['product'].split('_')[-3]), []).append(v)
out = R + f'cssok_{nm}_{k0}of{n0}.json'; D = json.load(open(out)) if os.path.exists(out) else []; done = {tuple(d['key']) for d in D if d['state'] != 'no answer'}; D = [d for d in D if d['state'] != 'no answer']
for i, k in enumerate(sorted(k for k in N if len(N[k]) >= 2)):
    if i % n0 != k0 or k in done: continue
    L = sorted(N[k], key=lambda v: v['jd_mid']); a, b = L[0], L[-1]; ob = dict(catalina_lemmon='G96', catalina_bokneosurvey='V00', spacewatch='691')[k[1]]; r0, d0 = a['ra'], a['dec']; z = None; rad = .8 if k[1] != 'spacewatch' else .4
    for q in range(7):
        try: z = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': a['jd_mid'], '-ra': r0, '-dec': d0, '-rd': rad, '-mime': 'json', '-observer': ob, '-output': 'all', '-filter': 0}, timeout=90).json(); break
        except Exception: time.sleep(3 + 3 * q)
    r = dict(key=list(k), night=Time(k[0] + .7, format='jd').iso[:10]); 
    if z is None: r['state'] = 'no answer'; D.append(r); json.dump(D, open(out, 'w'), indent=0); print(r, flush=True); continue
    z = [v for v in z if isinstance(v, dict) and 16 < float(v['VMag (mag)']) < 19.3 and v.get('Num')]; z.sort(key=lambda v: float(v['VMag (mag)'])); T = []
    for v in z:
        if len(T) >= 4: break
        c = SkyCoord(v['RA (hms)'], v['DEC (dms)'], unit=('hourangle', 'deg')); kr = [x for x in v if x.startswith('dRA')][0]; kd = [x for x in v if x.startswith('dDEC')][0]; res = []
        for m in (a, b):
            h = (m['jd_mid'] - a['jd_mid']) * 24; ra, de = css.off(c.ra.deg, c.dec.deg, float(v[kr]) * h, float(v[kd]) * h); ra, de = float(ra), float(de); lim = C[m['product']]
            f = css.fetch(m['cutout'], ra, de, 7.)
            if f is None: continue
            try: I = css.Img(f, m['jd_mid'])
            except Exception: continue
            if not I.ok: continue
            g = np.arange(-6, 6.1, .5); GX, GY = [q.ravel() for q in np.meshgrid(g, g)]; fl, e = I.flux(*css.off(ra, de, GX, GY)); s = fl / e
            if np.isfinite(s).mean() < .7: continue
            j = int(np.nanargmax(s)); res.append((round(float(GX[j]), 1), round(float(GY[j]), 1), round(float(s[j]), 1), round(float(np.nanmax(s[np.hypot(GX, GY) <= 1.5])), 1)))
        if len(res) == 2: T.append(dict(num=v['Num'], V=v['VMag (mag)'], rate=round(float(np.hypot(float(v[kr]), float(v[kd]))), 1), found=bool(all(q[3] > 8 and np.hypot(*q[:2]) <= 1.6 for q in res)), first_last=res))
    n = sum(t['found'] for t in T); r.update(asteroids=T, found=n, tried=len(T), state='right' if n >= 2 and n >= len(T) / 2 or n == 1 and len(T) == 1 else 'wrong' if len(T) >= 2 and n == 0 else 'unclear'); D.append(r); json.dump(D, open(out, 'w'), indent=0, default=float); print(time.strftime('%H:%M:%S', time.gmtime()), r['night'], k[1][:14], r['state'], f'{n} of {len(T)}', [(t['V'], t['found'], t['first_last'][0][:3]) for t in T], flush=True)
