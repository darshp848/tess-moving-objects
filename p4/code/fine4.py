"""Viewer lists every 4 days, 2012.8 to 2025, where P4 is over 60 deg from the Sun: chips whose date is within 2.5 days and that hold the place. -> S/q/l4_fine.json"""
import os, json, numpy as np, lists4 as l, imgs; from concurrent.futures import ThreadPoolExecutor
J = np.arange(2456200.5, 2460900, 4.); A, D = l.places(J); s = -l.core.earth(J); sr = np.degrees(np.arctan2(s[:, 1], s[:, 0])); I = [i for i in range(len(J)) if abs((A[i] - sr[i] + 180) % 360 - 180) > 60]; I.sort(key=lambda i: J[i] < 2458100); out = {}
def f(i):
    try: return i, imgs.listing(A[i], D[i])
    except Exception as x: return i, repr(x)[:80]
n = e = 0; q = os.environ.get('W', '1')
with ThreadPoolExecutor(int(q)) as p:
    for i, r in p.map(f, I):
        n += 1
        if isinstance(r, str): e += 1; continue
        for c, b, t, s_ in r:
            if abs(t + 2400000.5 - J[i]) <= 2.6: a, d = l.places([t + 2400000.5 + s_ / 172800], 'W84'); out[c] = dict(chip=c, band=b, mjd=t, exp=s_, ra=float(a[0]), dec=float(d[0]), from_asked=[round(float((a[0] - A[i]) * 3600)), round(float((d[0] - D[i]) * 3600))]); print(json.dumps(out[c]), flush=True)
        if n % 50 == 0: print('#', n, len(I), e, flush=True); json.dump(list(out.values()), open(l.S + '/q/l4_fine.json', 'w'))
json.dump(list(out.values()), open(l.S + '/q/l4_fine.json', 'w')); print('# done', n, e)
