"""A signal at Mt Lemmon: list of images of G96 (PDS Small Bodies Node, service CATCH) that hold the place of the orbit from its places so far. No pixel is opened.
g96_list.py OBS.json OUT.json SIGNAL FROM TO"""
import sys, json, time, requests, numpy as np, cloud, orbfit
from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
obs = [tuple(o) for o in [[*q[:4], np.array(q[4]) if isinstance(q[4], list) else q[4]] for q in json.load(open(sys.argv[1]))]]; C = cloud.Cloud(sys.argv[3], n=4000, span=80); f = orbfit.fit(C, obs); print('chi2 %.1f' % f['chi'], f['el'], flush=True)
lo, hi = Time(sys.argv[4]).mjd, Time(sys.argv[5]).mjd; G = np.arange(lo, hi, 5.); P = orbfit.where(f, list(G + 2.5), ['g96'] * len(G), n=300)
def day(m, name):
    """The list is one day late for some nights; the date in the file name is right (known fault, css_dates.py of branch archive-hunt)."""
    n = name.split(':')[-1].replace('g96.19', 'g96_2019').split('_')[1][:8]
    return m if not n.isdigit() else m - np.floor(m - Time(f'{n[:4]}-{n[4:6]}-{n[6:]}').mjd)
def q(i):
    p = P[i]
    if p[2] > 400: return []
    for k in range(4):
        try:
            z = requests.get('https://catch-api.astro.umd.edu/fixed', params=dict(ra=f'{p[0]:.5f}', dec=f'{p[1]:.5f}', sources='catalina_lemmon', start_date=Time(G[i], format='mjd').iso[:16], stop_date=Time(G[i] + 5, format='mjd').iso[:16], radius=20), timeout=90)
            if z.ok: return z.json()['data']
        except (requests.RequestException, ValueError, KeyError): pass
        time.sleep(3 + 3 * k)
    print('failed', i, flush=True); return []
with ThreadPoolExecutor(2) as ex: L = {v['product_id']: v for r in ex.map(q, range(len(G))) for v in r}
L = list(L.values()); m = [day((v['mjd_start'] + v['mjd_stop']) / 2, v['product_id']) for v in L]; print(len(L), 'images near', flush=True); W = orbfit.where(f, m, ['g96'] * len(m), n=300); out = []
for v, t, p in zip(L, m, W):
    A = np.array([[float(x) for x in c.split(':')] for c in v['fov'].split(',')]); x = ((A[:, 0] - p[0] + 180) % 360 - 180) * np.cos(np.radians(p[1])) * 3600; y = (A[:, 1] - p[1]) * 3600; e = np.roll(x, -1) - x, np.roll(y, -1) - y; c = (x * e[1] - y * e[0]) / np.hypot(*e); s = c if c.sum() > 0 else -c
    if s.min() > 12: out.append(dict(product=v['product_id'], cutout=v['cutout_url'].split('?')[0], mjd=t, utc=Time(t, format='mjd').iso[:19], ra=p[0], dec=p[1], sig=[round(p[2], 2), round(p[3], 2)], exp=v['exposure'], maglimit=v['maglimit'], seeing=v['seeing']))
out.sort(key=lambda o: o['mjd']); json.dump(out, open(sys.argv[2], 'w'), indent=0); N = {}
for o in out: N.setdefault(int(o['mjd']), []).append(o)
for k, v in N.items(): print(v[0]['utc'], len(v), 'images', v[0]['exp'], 's  place %.5f %.5f' % (v[0]['ra'], v[0]['dec']), 'sigma', v[0]['sig'], 'limit', v[0]['maglimit'], 'seeing', v[0]['seeing'])
