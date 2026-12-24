"""Images of Spacewatch, Mt Lemmon and Bok (PDS Small Bodies Node, service CATCH, no account) that hold the object. List only, no pixel.
python catch.py NAME ORBIT.json OUT.json"""
import sys, json, time, requests, numpy as np, eph; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
nm, f, out = sys.argv[1:4]; o = json.load(open(f)); F = eph.integrate(np.array(o['state']), o['epoch'], 2452600, 2461420)
SRC = {'catalina_lemmon': ('G96', '2019-11-20', '2026-11-01'), 'catalina_bokneosurvey': ('V00', '2025-01-10', '2026-11-01'), 'spacewatch': ('691', '2003-03-20', '2016-12-31')}
import os; SRC = {k: v for k, v in SRC.items() if k in os.environ.get('ONLY', ','.join(SRC)).split(',')}
at = lambda j, s='568': [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), s)[:2]]
def q(a):
    src, j = a; r, d = at(np.linspace(j, j + 10, 6)); r0, d0 = r[2:4].mean() if np.ptp(r) < 180 else r[2], d[2:4].mean(); w = np.hypot((r - r0) * np.cos(np.radians(d0)), d - d0).max() * 60 + 1.5
    e = eph.observer(np.array([j + 5.]), '568')[0][:3]; s = -(e - np.ravel(eph.body(10, eph.utc2tdb(j + 5.)))[:3]); s /= np.linalg.norm(s); u = np.array([np.cos(np.radians(d0)) * np.cos(np.radians(r0)), np.cos(np.radians(d0)) * np.sin(np.radians(r0)), np.sin(np.radians(d0))])
    if np.degrees(np.arccos(u @ s)) < 50: return 'sun'
    p = dict(ra=f'{r0:.5f}', dec=f'{d0:.5f}', sources=src, start_date=Time(j, format='jd').iso[:16], stop_date=Time(j + 10, format='jd').iso[:16], radius=round(float(w), 1)); er = ''
    for k in range(5):
        try:
            z = requests.get('https://catch-api.astro.umd.edu/fixed', params=p, timeout=90)
            if z.ok: return z.json()['data']
            er = str(z.status_code)
        except (requests.RequestException, ValueError, KeyError) as x: er = type(x).__name__
        time.sleep(2 + 3 * k)
    return 'ERR ' + er
def inside(fov, r, d):
    P = np.array([[float(x) for x in v.split(':')] for v in fov.split(',')]); x = ((P[:, 0] - r + 180) % 360 - 180) * np.cos(np.radians(d)) * 3600; y = (P[:, 1] - d) * 3600; c = x * np.roll(y, -1) - np.roll(x, -1) * y; L = np.hypot(np.roll(x, -1) - x, np.roll(y, -1) - y); s = c / L; return float(s.min() if s.sum() > 0 else (-s).min())
A = [(s, j) for s, (_, a, b) in SRC.items() for j in np.arange(Time(a).jd, Time(b).jd, 10.)]; R = []; n = dict(err=0, sun=0); K = {}
with ThreadPoolExecutor(3) as ex:
    for i, (a, r) in enumerate(zip(A, ex.map(q, A))):
        if isinstance(r, str): n['sun' if r == 'sun' else 'err'] += 1; r = []
        for v in r:
            jm = (v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5; ra, de = at(jm, SRC[a[0]][0]); e = inside(v['fov'], ra[0], de[0])
            if e > -30: K[v['product_id']] = dict(source=a[0], product=v['product_id'], jd_mid=jm, utc=Time(jm, format='jd').iso, exp=v['exposure'], filt=v['filter'], maglimit=v['maglimit'], seeing=v['seeing'], ra=float(ra[0]), dec=float(de[0]), edge_arcsec=round(e, 1), archive=v['archive_url'], cutout=(v['cutout_url'] or '').split('?')[0])
        if i % 60 == 0: print(time.strftime('%H:%M:%S', time.gmtime()), i, 'of', len(A), 'windows; near the sun', n['sun'], 'failed', n['err'], 'images', len(K), flush=True)
R = sorted(K.values(), key=lambda v: v['jd_mid']); json.dump(dict(object=nm, orbit=f, asked=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), windows=len(A), near_sun=n['sun'], failed=n['err'], images=R), open(out, 'w'), indent=0)
for s in SRC: v = [r for r in R if r['source'] == s and r['edge_arcsec'] > 5]; N = {}; [N.setdefault(int(r['jd_mid'] - .2), []).append(r) for r in v]; print(nm, s, 'images on the place', len(v), 'nights', len(N), [(Time(k + .7, format='jd').iso[:10], len(x), x[0]['exp']) for k, x in sorted(N.items())][:80])
