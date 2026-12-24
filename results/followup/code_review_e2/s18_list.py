"""List ZTF science images (IRSA IBE) along the record's orbit of S7 1-4 (783.8,1741.8), propagated with the reviewer's integrator. No pixels."""
import sys, json, io, csv, time, numpy as np, requests, concurrent.futures as cf; sys.path.insert(0, '/root/work/rev2'); import orb
_s = json.load(open('/root/work/rev2/s18_state.json')); X = np.array(_s['X']); JD0 = _s['jd0']
PAL = (-116.8597, 33.3581, 1700.)
T = orb.Traj(X, JD0, 2458150., 2461100.)
def place(mjd):
    p, jd = orb.site_obs(mjd, *PAL); ra, de, r = T.sky(jd, p); return ra[:, 0], de[:, 0], r[:, 0]
if __name__ == '__main__':
    step = 6.; m = np.arange(float(sys.argv[1]), float(sys.argv[2]), step) if __name__ == '__main__' else None; ra, de, _ = place(m); S = requests.Session(); S.headers['User-Agent'] = 'astro-review-client'
    def q(k):
        for a in range(4):
            try:
                r = S.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra[k]:.5f},{de[k]:.5f}', ct='csv', WHERE=f'obsjd>{m[k] - step / 2 + 2400000.5:.4f} AND obsjd<={m[k] + step / 2 + 2400000.5:.4f}'), timeout=(10, 60))
                if r.status_code == 200: return list(csv.DictReader(io.StringIO(r.text)))
                err = r.status_code
            except Exception as e: err = str(e)[:60]
            time.sleep(3 * (a + 1))
        print('FAILED', m[k], err, flush=True); return None
    with cf.ThreadPoolExecutor(4) as ex: R = list(ex.map(q, range(len(m))))
    rows = [r for x in R if x for r in x]; bad = [float(m[k]) for k, x in enumerate(R) if x is None]
    json.dump(dict(rows=rows, failed=bad), open('/root/work/rev2/s18_rows_%s.json' % sys.argv[1], 'w')); print(len(rows), 'rows; failed windows', bad)
    mj = np.array([float(r['obsjd']) - 2400000.5 for r in rows]); 
    for a, b in ((58200, 58420), (58420, 58780), (58780, 59150), (59150, 59373.4), (59373.4, 59500), (59500, 59880), (59880, 60240), (60240, 60600), (60600, 61100)):
        s = (mj > a) & (mj <= b); print(a, b, int(s.sum()), {f: sum(1 for r, t in zip(rows, s) if t and r['filtercode'] == f) for f in ('zg', 'zr', 'zi')})
