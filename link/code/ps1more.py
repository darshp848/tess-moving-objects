"""Second pass for A14: the archive's own list (ps1filenames) shows more warps than CATCH. All r and i warps of the best nights, S/N at the place."""
import urllib.request, json, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from astropy.time import Time
import predict, ps1warp as W
N = ['2011-11-25', '2012-10-24', '2012-10-27', '2012-11-03', '2012-11-30', '2013-11-25', '2013-11-29', '2013-12-09', '2014-02-25', '2014-10-08', '2014-11-04', '2014-12-02', '2014-12-08']
def u(x): return urllib.request.urlopen(x, timeout=45).read()
def one(a):
    d, ra, de = a; m = Time(d).mjd
    try: t = u(f'https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={ra:.5f}&dec={de:.5f}&type=warp&filters=ri').decode().splitlines()
    except Exception as e: print('no list', d, e); return []
    h = t[0].split(); return [dict(mjd_mid=float(q['mjd']) + 40 / 172800, filter=q['filter'], product=q['shortname']) for q in (dict(zip(h, l.split())) for l in t[1:]) if m <= float(q['mjd']) < m + 1]
def dl(q):
    n = q['product']; p = '/tmp/w/warp/' + n; c = n.split('.')
    if not os.path.exists(p):
        try: b = u(f'https://ps1images.stsci.edu/rings.v3.skycell/{c[3]}/{c[4]}/{n}'); open(p, 'wb').write(b)
        except Exception as e: print(n, e)
if __name__ == '__main__':
    s = predict.build('A14', new=False); f = s.fit(); ra, de, V, jd = predict.at(s, f, [d + 'T08:00:00' for d in N], ['F51'] * len(N))
    with ThreadPoolExecutor(6) as ex: L = [q for r in ex.map(one, zip(N, ra, de)) for q in r]
    ra, de, V, jd = predict.at(s, f, [Time(q['mjd_mid'], format='mjd').isot for q in L], ['F51'] * len(L)); [q.update(ra=float(a), dec=float(d)) for q, a, d in zip(L, ra, de)]; print(len(L), 'warps')
    with ThreadPoolExecutor(8) as ex: list(ex.map(dl, L))
    with ProcessPoolExecutor(3) as ex: L = list(ex.map(W.get, L))
    json.dump(L, open('/home/user/tess-moving-objects/link/work/A14_ps1_all.json', 'w'), indent=0)
    for q in sorted(L, key=lambda q: q['mjd_mid']): print(Time(q['mjd_mid'], format='mjd').isot[:19], q['filter'], q['product'].split('skycell.')[-1], *(f'{k}={q[k]}' for k in ('error', 'fwhm', 'lim5', 'sn0', 'sn_max', 'off', 'masked') if k in q))
