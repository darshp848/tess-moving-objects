"""Second try of the time check for nights that are not "right" yet, with fainter asteroids and a cleaner test in crowded fields: the light at the asteroid's place in the first image minus the light at the same sky place in the last image, and the other way round. Found = both differences at 5 sigma or more, and the light centre within 1.6".
python css_ok2.py AST.json OUT k n NAME [NAME ...]"""
import sys, json, os, time, glob, numpy as np, css
R = '../../results/archive/'; inp, out, k0, n0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); D = json.load(open(out)) if os.path.exists(out) else []; done = {(d['object'], tuple(d['key'])) for d in D}
for nm in sys.argv[5:]:
    for f in glob.glob(R + f'cssok_{nm}_*.json'): done |= {(nm, tuple(d['key'])) for d in json.load(open(f)) if d['state'] == 'right'}
g = np.arange(-1.5, 1.6, .5); GX, GY = [q.ravel() for q in np.meshgrid(g, g)]; T_ = [r for r in json.load(open(inp)) if r['object'] in sys.argv[5:] and (r['object'], tuple(r['key'])) not in done]
for i, r in enumerate(T_):
    if i % n0 != k0: continue
    T = []
    for v in r['asteroids'][:14]:
        if len(T) >= 5: break
        (r1, d1), (r2, d2) = v['places']; mv = np.hypot((r1 - r2) * np.cos(np.radians(d1)), d1 - d2) * 3600
        if mv < 4: continue
        I = []
        for m in r['images']:
            f = css.fetch(m['cutout'], r1, d1, 7.)
            try: I.append(css.Img(f, m['jd_mid']))
            except Exception: break
        if len(I) < 2 or not all(q.ok for q in I): continue
        res = []
        for (ra, de), A, B in (((r1, d1), I[0], I[1]), ((r2, d2), I[1], I[0])):
            q = css.off(ra, de, GX, GY); fa, ea = A.flux(*q); fb, eb = B.flux(*q); s = (fa - fb) / np.hypot(ea, eb)
            if np.isfinite(s).mean() < .7: break
            j = int(np.nanargmax(s)); res.append((round(float(GX[j]), 1), round(float(GY[j]), 1), round(float(s[j]), 1), round(float(22 - 2.5 * np.log10(max((fa - fb)[j], 1e-3))), 2)))
        if len(res) == 2: T.append(dict(num=v['num'], V=v['V'], moved=round(float(mv), 1), found=bool(all(q[2] >= 5 and np.hypot(*q[:2]) <= 1.6 for q in res)), first_last=res))
    n = sum(t['found'] for t in T); d = dict(object=r['object'], key=r['key'], night=r['night'], second_try=True, asteroids=T, found=n, tried=len(T), state='right' if (n >= 2 and n >= len(T) / 2) or (n == 1 and len(T) == 1) else 'wrong' if len(T) >= 2 and n == 0 else 'unclear'); D.append(d); json.dump(D, open(out, 'w'), indent=0, default=float); print(time.strftime('%H:%M:%S', time.gmtime()), d['object'], d['night'], r['key'][1][:14], d['state'], f'{n} of {len(T)}', [(t['V'], t['found'], t['first_last'][0], t['first_last'][1]) for t in T], flush=True)
