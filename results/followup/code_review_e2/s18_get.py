"""Download ZTF difference-image cutouts (IRSA) centred on the predicted place of each image. ztf_get.py MJD0 MJD1"""
import sys, json, os, time, numpy as np, requests, concurrent.futures as cf, threading; sys.path.insert(0, '/root/work/rev2'); import s18_list as Z
a, b = float(sys.argv[1]), float(sys.argv[2]); R = json.load(open('/root/work/rev2/s18_rows.json'))['rows']; R = [r for r in R if a < float(r['obsjd']) - 2400000.5 <= b]
seen = set(); R = [r for r in R if not (r['filefracday'] + r['ccdid'] + r['qid'] in seen or seen.add(r['filefracday'] + r['ccdid'] + r['qid']))]
os.makedirs('/root/work/rev2/s18', exist_ok=True); tl = threading.local(); mj = np.array([float(r['obsjd']) - 2400000.5 + float(r['exptime']) / 2 / 86400 for r in R]); ra, de, _ = Z.place(mj)
def get(k):
    r = R[k]; f = r['filefracday']; n = f"ztf_{f}_{int(r['field']):06d}_{r['filtercode']}_c{int(r['ccdid']):02d}_{r['imgtypecode']}_q{r['qid']}_scimrefdiffimg.fits.fz"; out = f'/root/work/rev2/s18/{n}'
    if os.path.exists(out) or os.path.exists(out + '.none'): return 0
    if not hasattr(tl, 's'): tl.s = requests.Session(); tl.s.headers['User-Agent'] = 'astro-review-client'
    u = f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{f[:4]}/{f[4:8]}/{f[8:]}/{n}"
    for t in range(4):
        try:
            q = tl.s.get(u, params=dict(center=f'{ra[k]:.6f},{de[k]:.6f}', size='150arcsec', gzip='false'), timeout=(10, 60))
            if q.status_code == 200 and q.content[:6] == b'SIMPLE': open(out, 'wb').write(q.content); return 1
            if q.status_code in (400, 404): open(out + '.none', 'w').write(str(q.status_code) + q.text[:200]); return 0
            err = q.status_code
        except Exception as e: err = str(e)[:60]
        time.sleep(3 * (t + 1))
    print('FAILED', n, err, flush=True); return 0
t0 = time.time(); done = 0
with cf.ThreadPoolExecutor(4) as ex:
    for i, x in enumerate(ex.map(get, range(len(R)))):
        done += x
        if i % 100 == 0: print(i, len(R), done, '%.0f s' % (time.time() - t0), flush=True)
json.dump([dict(r, mjd=float(m), pra=float(x), pde=float(y)) for r, m, x, y in zip(R, mj, ra, de)], open(f'/root/work/rev2/s18_meta_{int(a)}_{int(b)}.json', 'w')); print('done', len(R), done)
