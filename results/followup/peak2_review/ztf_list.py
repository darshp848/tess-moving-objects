import json, numpy as np, orb, csv, io, time, sys, os, net
from concurrent.futures import ThreadPoolExecutor
S = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_years.json'))['all']
f = orb.integrate(np.array(S['barycentric_icrf_state']), S['epoch_jd_tdb'], 2458150., 2461420.)
ts = np.arange(2458190., 2461400., 20.); ra, de, _ = orb.radec(f, ts, 'I41')
H = {'User-Agent': 'research-client/1.0'}
done = json.load(open('ztf_rows_part.json')) if os.path.exists('ztf_rows_part.json') else {}
def one(k):
    if str(k) in done: return done[str(k)]
    code, body = net.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS=f'{ra[k]:.5f},{de[k]:.5f}', SIZE='1.3', INTERSECT='OVERLAPS', ct='csv', WHERE=f'obsjd>={ts[k]-10} AND obsjd<{ts[k]+10}'), timeout=150)
    t = body.decode('utf8', 'replace')
    if code == 200 and t.startswith('in_row_id'): return list(csv.DictReader(io.StringIO(t)))
    if code == 200 and len(t.strip()) == 0: return []
    return None
t0 = time.time()
with ThreadPoolExecutor(5) as p:
    for k, L in enumerate(p.map(one, range(len(ts)))):
        if L is not None: done[str(k)] = L
        if k % 5 == 0: json.dump(done, open('ztf_rows_part.json', 'w')); print(k, len(ts), sum(len(v) for v in done.values()), round(time.time() - t0), flush=True)
json.dump(done, open('ztf_rows_part.json', 'w'))
# keep rows whose footprint holds the predicted place
out = {}
for L in done.values():
    for x in L: out[x['filefracday'] + '_' + x['ccdid'] + '_' + x['qid']] = x
R = list(out.values()); jd = np.array([float(x['obsjd']) for x in R]); pr, pd, _ = orb.radec(f, jd, 'I41'); keep = []
for x, a, d in zip(R, pr, pd):
    P = np.array([[float(x[f'ra{i}']), float(x[f'dec{i}'])] for i in (1, 2, 3, 4)]); u = (P[:, 0] - a) * np.cos(np.radians(d)); v = P[:, 1] - d
    cr = [u[i] * v[(i + 1) % 4] - u[(i + 1) % 4] * v[i] for i in range(4)]
    if all(c > 0 for c in cr) or all(c < 0 for c in cr):
        # margin from the edge: 60 arcsec
        dmin = min(abs(c) / np.hypot(u[(i + 1) % 4] - u[i], v[(i + 1) % 4] - v[i]) for i, c in enumerate(cr))
        if dmin > 60 / 3600: x['pra'] = a; x['pdec'] = d; keep.append(x)
json.dump(dict(rows=keep, missing=[k for k in range(len(ts)) if str(k) not in done]), open('ztf_rows.json', 'w')); print('done', len(R), len(keep), 'missing', [k for k in range(len(ts)) if str(k) not in done])
