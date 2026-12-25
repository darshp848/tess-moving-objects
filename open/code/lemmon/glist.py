"""Mt Lemmon (G96) images near the sector that hold the orbit cloud. List only, no pixels.
python glist.py C16 K02 ...  -> $S/g96/lists/<no>.json (CATCH service of the PDS small-bodies node). Times: the date in the file name rules (list times can be wrong by one day)."""
import sys, os, json, time, requests, numpy as np, cloud; from astropy.time import Time; from datetime import datetime
P = os.environ['S'] + '/g96/'; API = 'https://catch-api.astro.umd.edu/fixed'; DAYS = 45
def make(no, n=3000, seed=0):
    if no[0] == 'C': return cloud.Cloud(no, n=n, seed=seed)
    o = {q['no']: q for q in json.load(open(os.environ['S'] + '/workk/tracks.json'))}[no]; return cloud.Cloud(no, n=n, seed=seed, track=o, sector=o['sector'])
def fix(mjd, name):
    h = (Time(mjd, format='mjd').datetime - datetime.strptime(name.split('_')[1], '%Y%m%d')).total_seconds() / 24 / 3600; return mjd - np.floor(h)
def ask(ra, de, a, b, rad, how='ImageIntersectsArea'):
    for k in range(5):
        try:
            z = requests.get(API, params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', sources='catalina_lemmon', start_date=Time(a, format='mjd').iso[:16], stop_date=Time(b, format='mjd').iso[:16], radius=round(float(rad), 1), intersection_type=how), timeout=90)
            if z.ok: return z.json()['data']
            e = z.status_code
        except (requests.RequestException, ValueError, KeyError) as x: e = type(x).__name__
        time.sleep(4 + 6 * k)
    raise RuntimeError(f'CATCH {e}')
def inside(fov, r, d):
    """Distance in arcsec from the nearest edge (positive inside)."""
    P = np.array([[float(x) for x in v.split(':')] for v in fov.split(',')]); c = np.cos(np.radians(d.mean())); x = ((P[:, 0][:, None] - r + 180) % 360 - 180) * c * 3600; y = (P[:, 1][:, None] - d) * 3600; x2, y2 = np.roll(x, -1, 0), np.roll(y, -1, 0); L = np.hypot(x2 - x, y2 - y); g = L.max(1) > 1; s = ((x * y2 - x2 * y) / np.maximum(L, 1e-9))[g]; return np.where(s.sum(0) > 0, s.min(0), (-s).min(0))
if __name__ == '__main__':
    for no in sys.argv[1:]:
        f = f'{P}lists/{no}.json'
        if os.path.exists(f): continue
        t0 = time.time(); C = make(no); T = C.mjd0 + np.linspace(-DAYS, DAYS, 7); pl = [C.places(t, 'g96') for t in T]; r0, d0 = np.median(pl[3][0]), np.median(pl[3][1]); c = np.cos(np.radians(d0)); sz = []
        for r, d in pl: x = ((r - np.median(r) + 180) % 360 - 180) * c * 3600; y = (d - np.median(d)) * 3600; sz.append([round(float(np.percentile(np.abs(q), 99.5))) for q in (x, y)])
        rad = max(np.percentile(np.hypot(((r - r0 + 180) % 360 - 180) * c, d - d0), 99.5) for r, d in pl) * 60 + 2; rad = min(rad, 119.); L = []
        try: Z = ask(r0, d0, C.mjd0 - DAYS - 2, C.mjd0 + DAYS + 2, rad)
        except Exception as e: print(no, 'FAILED', e, flush=True); continue
        for v in Z:
            nm = v['product_id'].split(':')[-1]; t = fix((v['mjd_start'] + v['mjd_stop']) / 2, nm)
            if abs(t - C.mjd0) > DAYS: continue
            r, d = C.places(t, 'g96'); e = inside(v['fov'], r, d); fr = float((e > 20).mean())
            x = np.abs((r - np.median(r) + 180) % 360 - 180) * c * 3600; big = int(max(np.percentile(x, 99.5), np.percentile(np.abs(d - np.median(d)) * 3600, 99.5)))
            if fr > .02: L.append(dict(half99=big, name=nm, t=t, listed=(v['mjd_start'] + v['mjd_stop']) / 2, frac=round(fr, 3), exp=v['exposure'], mlim=v['maglimit'], see=v['seeing'], f='x', cut=(v['cutout_url'] or '').split('?')[0]))
        L.sort(key=lambda r: r['t']); N = {}
        for r in L: N.setdefault(int(r['t'] - .2), []).append(r)
        out = dict(no=no, V=C.o['V'], mjd0=C.mjd0, sector=C.o['sector'], size99=sz, ra=float(r0), dec=float(d0), asked=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), images=L, nights={Time(k + .2, format='mjd').iso[:10]: dict(n=len(v), half99=v[0]['half99'], frac=max(r['frac'] for r in v), mlim=round(float(np.median([r['mlim'] or 0 for r in v])), 1), dt=round(k + .5 - C.mjd0)) for k, v in sorted(N.items())}); json.dump(out, open(f, 'w'))
        print(no, 'S%d' % C.o['sector'], 'V%.1f' % C.o['V'], 'size', sz, 'images', len(L), 'nights', len(N), 'whole', sum(v['frac'] > .95 for v in out['nights'].values()), [(q['dt'], q['n'], q['frac'], q['half99']) for q in out['nights'].values()], '%.0fs' % (time.time() - t0), flush=True)
