"""Is the time label of a Mt Lemmon / Bok night right? Known asteroids of V 15.8 to 20 must be at their computed places (ast_local.py) in the first and the last image. No look at our objects.
python css_ok.py AST.json OUT k n [NAME]"""
import sys, json, os, time, numpy as np, css
inp, out, k0, n0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); only = sys.argv[5] if len(sys.argv) > 5 else ''; D = json.load(open(out)) if os.path.exists(out) else []; done = {(d['object'], tuple(d['key'])) for d in D}
for i, r in enumerate(json.load(open(inp))):
    if i % n0 != k0 or (r['object'], tuple(r['key'])) in done or (only and r['object'] != only): continue
    T = []
    for v in r['asteroids'][:9]:
        if len(T) >= 4: break
        res = []
        for m, (ra, de) in zip(r['images'], v['places']):
            f = css.fetch(m['cutout'], ra, de, 7.)
            if f is None: break
            try: I = css.Img(f, m['jd_mid'])
            except Exception: break
            if not I.ok: break
            g = np.arange(-6, 6.1, .5); GX, GY = [q.ravel() for q in np.meshgrid(g, g)]; fl, e = I.flux(*css.off(ra, de, GX, GY)); s = fl / e
            if np.isfinite(s).mean() < .7: break
            j = int(np.nanargmax(s)); res.append((round(float(GX[j]), 1), round(float(GY[j]), 1), round(float(s[j]), 1)))
        if len(res) == 2: T.append(dict(num=v['num'], V=v['V'], found=bool(all(q[2] > 8 and np.hypot(*q[:2]) <= 1.6 for q in res)), first_last=res))
    n = sum(t['found'] for t in T); d = dict(object=r['object'], key=r['key'], night=r['night'], asteroids=T, found=n, tried=len(T), state='right' if (n >= 2 and n >= len(T) / 2) or (n == 1 and len(T) == 1) else 'wrong' if len(T) >= 2 and n == 0 else 'unclear'); D.append(d); json.dump(D, open(out, 'w'), indent=0, default=float); print(time.strftime('%H:%M:%S', time.gmtime()), d['object'], d['night'], r['key'][1][:14], d['state'], f'{n} of {len(T)}', [(t['V'], t['found'], t['first_last'][0]) for t in T], flush=True)
