"""python fetch.py NAME ...   image list (IRSA) and raw cutouts of difference image and PSF. 4 requests at a time, resumable."""
from common import *
import requests
TRY = [6]; tl = threading.local(); ST = []; t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.0f}s', *a, flush=True)


def get(url, params=None, tries=40):
    for k in range(tries):
        if not hasattr(tl, 's'): tl.s = requests.Session()
        q = time.time()
        try:
            r = tl.s.get(url, params=params, timeout=(6, 12 if 'data' in url else 45), headers=UA)
            if r.status_code == 404: return None
            if r.ok and len(r.content) > 100: ST.append((time.time() - q, 'ok')); return r.content
            ST.append((time.time() - q, r.status_code))
        except requests.RequestException as e: ST.append((time.time() - q, type(e).__name__)); tl.s = requests.Session()
        time.sleep(min(.5 + k / 2, 4))
    raise RuntimeError('no answer')


def listing(name):
    o = OBJ[name]; fn = DL + f'lists/{name}.json'
    if os.path.exists(fn): return json.load(open(fn))
    A22 = name == 'A22'; step = 3. if A22 else 8.; w = [x for v in o['windows'].values() for x in v]; lo, hi = min(a for a, _ in w), max(b for _, b in w)
    d = np.unique(np.concatenate([np.arange(a + step / 2, b + step / 2, step) for a, b in w])) if A22 or name == 'A13' else np.arange(lo + 4, hi + 4, 8.)
    d = d[(d + o['mj0']) > 58190]; ra, de = places(name, o['mj0'] + d); s = np.array([(known.sun_state(j)[0][0] - known.eph()[0, 3].compute(j) / known.AU) for j in o['mj0'] + 2400000.5 + d]); up = (known.sky2unit(ra, de).reshape(3, -1).T if known.sky2unit(ra, de).shape[0] == 3 else known.sky2unit(ra, de)); up = (up * s).sum(1) / np.linalg.norm(s, axis=1) < np.cos(np.deg2rad(70)); q = [(a, b, c) for a, b, c, u_ in zip(d, ra, de, up) if u_ or A22]
    def one(a):
        c = Path(DL + f'lists/q_{name}_{a[0]:.1f}.csv'); t = o['mj0'] + a[0] + 2400000.5
        if not c.exists(): c.write_bytes(get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS=f'{a[1]:.5f},{a[2]:.5f}', ct='csv', WHERE=f'obsjd>{t - step / 2 - .01:.4f} AND obsjd<{t + step / 2 + .01:.4f}')))
        return a[0], list(csv.DictReader(io.StringIO(c.read_text())))
    R = {}
    with cf.ThreadPoolExecutor(4) as p:
        for i, (a, L) in enumerate(p.map(one, q)):
            for x in L:
                j = float(x['obsjd']) - 2400000.5; day = j - o['mj0']; win = next((k for k, v in o['windows'].items() if any(l <= day <= h for l, h in v)), None)
                if int(x['infobits']) < 33554432 and win: im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_{x['imgtypecode']}_q{x['qid']}_sciimg.fits"; R[im] = dict(image=im, t=j + float(x['exptime']) / 172800, day=day, win=win, filt=x['filtercode'], maglim=float(x['maglimit']))
            if i % 10 == 9: say(name, 'list', i + 1, '/', len(q), len(R))
    rows = list(R.values()); n0 = len(rows)
    if not A22:                                      # published cuts: listed depth over 20.0, at most 8 per night and filter, deepest first
        g = {}; [g.setdefault((int(r['t']), r['filt']), []).append(r) for r in rows if r['maglim'] > 20]; rows = [r for v in g.values() for r in sorted(v, key=lambda r: -r['maglim'])[:8]]
    rows.sort(key=lambda r: r['t']); ra, de = places(name, np.array([r['t'] for r in rows])); [r.update(ra=float(a), dec=float(b)) for r, a, b in zip(rows, ra, de)]; json.dump(dict(listed=n0, rows=rows), open(fn, 'w')); say(name, 'listed', n0, 'kept', len(rows), {k: sum(r['win'] == k for r in rows) for k in o['windows']}); return dict(rows=rows)


def raw(name, r):
    c = Path(DL + f"raw/{name}_{r['image']}.npz")
    if c.exists(): return 0
    m = r['image'][:-len('_sciimg.fits')]; d = m[4:]; b = f'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{d[:4]}/{d[4:8]}/{d[8:14]}/{m}'
    try: x = get(b + '_scimrefdiffimg.fits.fz', dict(center=f"{r['ra']:.6f},{r['dec']:.6f}", size=f"{2 * OBJ[name]['half'] + 30}arcsec", gzip='false'), TRY[0]); y = get(b + '_diffimgpsf.fits', None, TRY[0]) if x else None
    except RuntimeError: return 2
    t = str(c) + f'.{os.getpid()}.npz'; np.savez(t, ok=bool(x and y), diff=np.frombuffer(x or b'0', 'u1'), psf=np.frombuffer(y or b'0', 'u1')); os.replace(t, c); return 1


if __name__ == '__main__':
    for TRY[0], names in ((5, sys.argv[1:]), (12, sys.argv[1:]), (12, sys.argv[1:])):      # first every object once, then the ones that gave no answer
        for name in names:
            L = listing(name)['rows']
            for go in range(1):
                with cf.ThreadPoolExecutor(4) as p:
                    n = [0, 0, 0]
                    for i, k in enumerate(p.map(lambda r: raw(name, r), L)):
                        n[k] += 1
                        if i % 25 == 24: say(name, 'cutouts', i + 1, '/', len(L), 'had, new, failed', n, {k: (len(v), round(float(np.mean(v)), 1)) for k in {b for _, b in ST} if (v := [a for a, b in ST if b == k])}); ST.clear()
                if not n[2]: break
            say(name, 'finished; failed', n[2])
