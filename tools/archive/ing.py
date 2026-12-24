"""Isaac Newton and William Herschel telescope images near the path (CASU ING archive, list only). python ing.py ORBIT.json"""
import sys, json, re, requests, time, numpy as np, eph; from astropy.time import Time; from astropy.coordinates import SkyCoord; from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); F = eph.integrate(np.array(o['state']), o['epoch'], 2451500, 2461420); at = lambda j: [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), '950')]
T = np.arange(2451545., 2461399., 2.); R, D = at(T); pts = []
for r, d in zip(R, D):
    if not any(np.hypot((r - a) * np.cos(np.radians(d)), d - b) < .8 for a, b in pts): pts.append((r, d))
def ask(r, d, rad, tel, ins):
    for k in range(4):
        try:
            z = requests.post('http://casu.ast.cam.ac.uk/casuadc/ingarch/displayResults', files={n: (None, v) for n, v in dict(coordinates=f'{r:.4f} {d:.4f}', radius=f'{rad:.1f}', telescope=tel, objname='', nightobs='', instrument=ins, waveband='', pattref='', runno='').items()}, timeout=90); m = re.search(r'returned (\d+) results', z.text)
            if m: break
        except requests.RequestException: m = None
        time.sleep(2 + k)
    if not m: return -1, ''
    if int(m[1]) <= 1000 or rad < 8: return int(m[1]), z.text
    t = z.text; n = 0; q = rad / 2 / 60                      # too many rows: seven smaller circles that cover this one
    for i in range(7):
        e, u = (0, 0) if i == 0 else (1.732 * q * np.cos(np.pi / 3 * i), 1.732 * q * np.sin(np.pi / 3 * i)); c, x = ask(r + e / np.cos(np.radians(d)), d + u, rad / 2 + 1, tel, ins); n += max(c, 0); t += x
    return 0, t
def one(a):
    p, (tel, ins) = a; return (tel, *ask(p[0], p[1], 75., tel, ins))
print('circles along the path', len(pts), flush=True); seen = {}; n = dict(INT=0, WHT=0); bad = 0; cut = 0; rows = 0
with ThreadPoolExecutor(3) as ex:
    for i, (tel, m, t) in enumerate(ex.map(one, [(p, q) for p in pts for q in ((('INT', 'WFC'),) if len(sys.argv) < 3 else (('WHT', 'ACAM'), ('WHT', 'PFIP')))])):
        bad += m < 0; cut += m > 1000
        for tr in re.findall(r'<tr.*?</tr>', t, re.S):
            c = [re.sub(r'<[^>]*>|\s+', ' ', x).strip() for x in re.findall(r'<td.*?</td>', tr, re.S)]; s = ' | '.join(c); g = re.search(r'(\d+:\d+:[\d.]+)\s+([+-]\d+:\d+:[\d.]+)', s); nt = re.search(r'\b((?:19|20)\d{6})\b', s); ut = re.findall(r'\b(\d\d:\d\d:\d\d)\b(?!\.)', s)
            if not (g and nt and ut): continue
            rows += 1; q = SkyCoord(g[1], g[2], unit=('hourangle', 'deg')); y = nt[1]; j = Time(f'{y[:4]}-{y[4:6]}-{y[6:]}T{ut[-1]}').jd; j += 1 if int(ut[-1][:2]) < 12 else 0
            if j < 2451545: continue
            a, d = at(j); e = float(np.hypot((q.ra.deg - a[0]) * np.cos(np.radians(d[0])), q.dec.deg - d[0]))
            if e < (.45 if tel == 'INT' else .25) and s not in seen: seen[s] = 1; print('  ', tel, round(e, 3), s[:200], flush=True)
        n[tel] += max(m, 0)
        if i % 50 == 49: print(i + 1, 'queries, rows', rows, 'failed', bad, 'cut at 1000:', cut, flush=True)
print('done', n, 'rows read', rows, 'failed', bad, 'cut at 1000:', cut, 'near the place', len(seen), flush=True)
