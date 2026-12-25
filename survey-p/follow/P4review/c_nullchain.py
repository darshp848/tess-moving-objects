"""Reviewer test: the chain of chain.py (same steps, same limits: S/N >= 3.5 and share <= 0.02 to join) started on shifted sky.
The whole search is moved by (dE, dN) arcsec on every night, on a lattice of 50 arcsec. A joined false place changes the orbit exactly as in chain.py.
Output: c_nullchain.json (partial results saved after every shift; resumes)."""
import sys, pickle, json, time, os
from pathlib import Path
sys.path[:0] = ['/home/user/tess-moving-objects/survey-p']
from follow import *
OUT = Path(__file__).with_name('c_nullchain.json'); nm = 'P4r2'
P = json.load(open(out(nm) / 'cloud.json')); M0 = []
for f in sorted((fi.W / 'nights').glob(f'{nm}_0_0_*')):
    n = pickle.load(open(f, 'rb'))
    if isinstance(n, dict): n.pop('e', None); M0.append(n)
cloud = lambda G: tight_cloud(P, G, 3000) if len(G) >= 6 else cloud_of(dict(P, ground=G), n=3000, seed=5)
cache = {}
def pred(G):
    k = tuple(round(g['ra'], 7) for g in G)
    if k not in cache:
        C = cloud(G); r, d, E, N = C.places([n['jd'] for n in M0], [n['archive'] for n in M0]); cache[k] = (r, d, E, N)
    return cache[k]
def chain(SH, seed, rows):
    rg = np.random.default_rng(seed); G = list(P['ground']); left = list(range(len(M0)))
    while left:
        try: r, d, E, N = pred(G)
        except BaseException as e: rows.append(dict(note='stopped: ' + str(e)[:120])); return rows
        el = {i: ellipse(E[:, i], N[:, i]) for i in left}; i = min(left, key=lambda i: el[i][0] * max(el[i][1], 1)); left.remove(i); n = M0[i]
        e = E[:, i] + wrap(r[i] - n['ra']) * np.cos(np.radians(n['dec'])) * 3600 + SH[0]; q = N[:, i] + (d[i] - n['dec']) * 3600 + SH[1]; m = region_mask(e, q, n['X'], n['Y']); row = dict(utc=n['utc'], region=[round(float(v), 1) for v in el[i][:2]]); rows.append(row)
        if m is None or np.isfinite(n['z'][m]).mean() < .5: row['note'] = 'unusable'; continue
        z = n['z']; b = np.nanmax(z[m]); J, I = np.where(m); L = len(z); c = []; t = 0
        while len(c) < 1000 and t < 60000:
            t += 1; a = rg.integers(-J.min(), L - J.max()); o = rg.integers(-I.min(), L - I.max())
            if abs(a) * n['step'] < 8 and abs(o) * n['step'] < 8: continue
            v = z[J + a, I + o]
            if np.isfinite(v).mean() >= .7: c.append(np.nanmax(v))
        c = np.array(c); k = np.nanargmax(np.where(m, z, np.nan)); y, x = np.unravel_index(k, m.shape); p = (1 + (c >= b).sum()) / (1 + len(c)); row.update(sn=round(float(b), 2), share=round(float(p), 4), cells=int(m.sum()), joined=bool(b >= 3.5 and p <= .02))
        if row['joined']: G.append(dict(place_of(n, dict(E=float(n['X'][0, x]), N=float(n['Y'][y, 0]), sig=float(np.hypot(n['fwhm'] / 2.355 * 1.414 / b, .4))), SH), sn=float(b)))
    return rows
R = json.load(open(OUT)) if OUT.exists() else {}
S = [(0, 0)] + [(a, b) for a in range(-250, 251, 50) for b in range(-250, 251, 50) if (a or b)]
t0 = time.time()
for s in S:
    k = f'{s[0]},{s[1]}'
    if k in R: continue
    R[k] = chain(s, abs(hash(s)) % 2 ** 31, [])
    OUT.write_text(json.dumps(R)); rows = R[k]
    print(time.strftime('%H:%M:%S', time.gmtime()), k, 'joined', sum(q.get('joined', False) for q in rows) if isinstance(rows, list) else rows, 'tested', sum('share' in q for q in rows) if isinstance(rows, list) else '', 'done', len(R), 'of', len(S), 'sec %.0f' % (time.time() - t0), flush=True)
