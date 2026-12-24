"""Session F. Chance rate of T1: the TNO-8 branch test on computed TESS tracks of catalogued distant objects (JPL SBDB,
a > 30 au), each at its own place on the Sector 7 date. Two-body step from the catalog epoch (enough for a rate).
Also T2: place of the passing branches of p1 at mid Sector 88 on the CCDs of camera 1."""
import sys, json, time, numpy as np, requests
import cloud as c, t8
from search import orbit, known
W = t8.W
def sbdb():
    f = W + 'sbdb_tno.json'
    try: return json.load(open(f))
    except Exception: pass
    for k in range(5):
        try:
            r = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'pdes,a,e,i,om,w,ma,epoch,H,condition_code,data_arc', 'sb-cdata': '{"AND":["a|GT|30","e|LT|0.95"]}', 'full-prec': 'true'}, timeout=120, headers={'User-Agent': 'python-requests'}); d = r.json()['data']; json.dump(d, open(f, 'w')); return d
        except Exception as x: print(x); time.sleep(5)
if __name__ == '__main__':
    D = [d for d in sbdb() if all(d[j] not in (None, '') for j in range(1, 8))]; A = np.array([[float(v) for v in d[1:8]] for d in D]); a, e, i, om, w, ma, ep = A.T
    T7 = t8.Track(7, c.track('slow', 335.8)[0]); O = T7.O; t = T7.t; jd0 = 2457000 + T7.t0
    M = np.radians(ma) + np.sqrt(orbit.GM / a**3) * (jd0 - ep); P, V = known.kepler_state(a * (1 - e), e, M, np.radians(i), np.radians(om), np.radians(w)); r = np.linalg.norm(P, axis=0)
    s, sv = known.sun_state(jd0); ok = np.where((r > 30) & (r < 60))[0]; print(len(D), 'orbits,', len(ok), 'at 30 to 60 au', flush=True)
    B = np.c_[(P + s.T).T, (V + sv.T).T][ok]; Ob = orbit.Orbits(B, np.full(len(ok), jd0), jd0 - 16, jd0 + 16, h=1.); U = np.stack([Ob.seen(2457000 + x, O(x))[0] for x in t], 0)       # (9, 3, n)
    out = []; t0 = time.time()
    for j, k in enumerate(ok):
        ra, de = known.unit2sky(U[:, :, j].T); T = t8.Track(7, dict(btjd=t.tolist(), ra=ra.tolist(), dec=de.tolist()), tess=O); q = t8.t1(T, n=12)
        best = min((v['dchi2'] for v in q.values() if v['dchi2'] is not None), default=None); out.append(dict(name=D[k][0], ra=round(float(ra[4]), 2), dec=round(float(de[4]), 2), chi2_line=round(T.chi_lin, 2), r=round(float(r[k]), 2), i=float(i[k]), a=float(a[k]), U=D[k][9], best=best, branch=min(q, key=lambda b: q[b]['dchi2'] if q[b]['dchi2'] is not None else 1e9)))
        if j % 200 == 0: print(j, len(ok), round(time.time() - t0), 's', 'passing so far', sum(1 for x in out if x['best'] is not None and x['best'] <= 9.21), flush=True); json.dump(out, open(W + 'chance1.json', 'w'))
    json.dump(out, open(W + 'chance1.json', 'w')); p = [x for x in out if x['best'] is not None and x['best'] <= 9.21]
    print('DONE', len(out), 'objects,', len(p), 'pass any branch'); print(json.dumps(p))
