"""Time check of the Bok nights: header clock, and every known asteroid to V 22.5 (SkyBoT, numbered or not) in the first and last image. python css_bokclock.py NAME"""
import sys, json, time, numpy as np, requests, css; from astropy.time import Time; from astropy.io import fits; from astropy.coordinates import SkyCoord; import astropy.units as u; from catch_geo import inside
R = '../../results/archive/'; nm = sys.argv[1]; N = {}; OUT = []; g = np.arange(-1.5, 1.6, .25); GX, GY = [q.ravel() for q in np.meshgrid(g, g)]; FC = json.load(open('/tmp/claude-0/s/710951617327/scratchpad/fov.json'))
for v in json.load(open(R + f'{nm}_catch.json'))['images']:
    if v['edge_arcsec'] > 12 and v['source'] == 'catalina_bokneosurvey': N.setdefault((int(v['jd_mid'] - .2), v['product'].split('_')[-3]), []).append(v)
for key, X in sorted(N.items()):
    if len(X) < 2: continue
    X.sort(key=lambda v: v['jd_mid']); a, b = X[0], X[-1]; H = {}
    for h in fits.open(css.fetch(a['cutout'], a['ra'], a['dec'], 7.)): H.update({k: h.header[k] for k in ('MJD', 'DATE-OBS', 'TIME-OBS', 'ST', 'LST', 'DATE-MID', 'EXPTIME') if k in h.header})
    r = dict(object=nm, night=Time(key[0] + .7, format='jd').iso[:10], key=[key[0], 'catalina_bokneosurvey', key[1]], used=Time(a['jd_mid'], format='jd').iso[:19], sidereal_time_from_used=Time(a['jd_mid'], format='jd').sidereal_time('apparent', longitude=-111.60040 * u.deg).to_string(unit=u.hour, sep=':', precision=0), header={k: str(v) for k, v in H.items()}); Z = None
    f0, f1 = FC.get(a['product']), FC.get(b['product'])
    if f0 is None or f1 is None: r['error'] = 'corners unknown'
    c0 = np.array([[float(x) for x in v.split(':')] for v in f0.split(',')]).mean(0) if f0 else (a['ra'], a['dec'])
    for q in range(8):
        try: Z = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': a['jd_mid'], '-ra': c0[0], '-dec': c0[1], '-rd': .8, '-mime': 'json', '-observer': 'V00', '-output': 'all', '-filter': 0}, timeout=60).json(); break
        except Exception: time.sleep(3 + 2 * q)
    T = []; r['skybot'] = None if Z is None else len(Z)
    for v in sorted([v for v in (Z or []) if isinstance(v, dict) and 15 < float(v['VMag (mag)']) < 22.5 and float(v['Err (arcsec)']) < 1.5], key=lambda v: float(v['VMag (mag)'])):
        if len(T) >= 6: break
        c = SkyCoord(v['RA (hms)'], v['DEC (dms)'], unit=('hourangle', 'deg')); dt = (b['jd_mid'] - a['jd_mid']) * 24; p1 = (c.ra.deg, c.dec.deg); kr, kd = [next(x for x in v if x.startswith(s)) for s in ('dRA', 'dDEC')]; p2 = tuple(float(q) for q in css.off(*p1, float(v[kr]) * dt, float(v[kd]) * dt))
        if f0 and min(inside(f0, *p1), inside(f1, *p2)) < 20: continue
        mv = np.hypot(float(v[kr]), float(v[kd])) * dt
        if mv < 1.5: continue
        I = []
        for m in (a, b):
            try: I.append(css.Img(css.fetch(m['cutout'], *p1, 7.), m['jd_mid']))
            except Exception: break
        if len(I) < 2 or not all(q.ok for q in I): continue
        res = []
        for p, A, B in ((p1, I[0], I[1]), (p2, I[1], I[0])):
            q = css.off(*p, GX, GY); fa, ea = A.flux(*q); fb, eb = B.flux(*q); s = (fa - fb) / np.hypot(ea, eb)
            if np.isfinite(s).mean() < .7: break
            j = int(np.nanargmax(s)); res.append((float(GX[j]), float(GY[j]), round(float(s[j]), 1), round(float(22 - 2.5 * np.log10(max((fa - fb)[j], 1e-3))), 2)))
        if len(res) == 2: T.append(dict(name=v['Name'], V=v['VMag (mag)'], err=v['Err (arcsec)'], moved=round(float(mv), 1), found=bool(all(q[2] >= 5 and np.hypot(*q[:2]) <= 1.6 for q in res)), first_last=res))
    n = sum(t['found'] for t in T); r.update(asteroids=T, found=n, tried=len(T), state='right' if (n >= 2 and n >= len(T) / 2) or (n == 1 and len(T) == 1) else 'wrong' if len(T) >= 2 and n == 0 else 'unclear'); OUT.append(r); print({k: v for k, v in r.items() if k != 'asteroids'}); [print('    ', t) for t in T]; json.dump(OUT, open(R + f'cssok2_bok_{nm}.json', 'w'), indent=0, default=float)
