"""CADC CAOM (TAP 'argus'): exposures of any telescope whose outline holds the predicted place. Lists only. Resumable."""
import sys, json, csv, io, re, time, numpy as np, requests
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from concurrent.futures import ThreadPoolExecutor
from matplotlib.path import Path as Poly
fit = sys.argv[1] if len(sys.argv) > 1 else 'tess2+2018+sep17'; out = O.W / 'cadc_list.json'
F = json.load(open(O.W / 'fits0.json'))[fit]; s = np.array(F['s'])
mjd = np.arange(55000., 61030., 10.); jd, ob = O.obs_site(mjd, None); tn, S = O.propagate(s, jd.min() - 30, jd.max() + 30); ra, de, _ = O.sky(tn, S, jd, ob); ra, de = ra[:, 0], de[:, 0]
su = O.sun(jd) - ob; u = np.c_[np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]; el = np.degrees(np.arccos((u * su).sum(1) / np.linalg.norm(su, axis=1)))
D = json.load(open(out)) if out.exists() else dict(done=[], rows={}, bad=[])
def place(m):
    j, o = O.obs_site(np.array([m]), None); a, d, _ = O.sky(tn, S, j, o); return a[0, 0], d[0, 0]
def one(a):
    m, r, d = a; key = f'{m:.0f}'
    if key in D['done']: return key, None
    Q = f"SELECT o.collection,o.instrument_name,o.observationID,p.productID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.calibrationLevel,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{r:.4f},{d:.4f},0.6),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {m-5} AND {m+5} AND o.collection NOT IN ('TESS','NEOSSAT') AND p.time_exposure>=20"
    for k in range(4):
        try:
            t = requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', params=dict(LANG='ADQL', FORMAT='csv', QUERY=Q), headers={'User-Agent': 'research-client/1.0'}, timeout=(10, 120))
            if t.ok and 'collection' in t.text[:200]:
                res = []
                for x in csv.DictReader(io.StringIO(t.text)):
                    v = [float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?', x['position_bounds'] or '')]
                    if len(v) < 6: continue
                    tm = float(x['time_bounds_lower']); pr, pd = place(tm + float(x['time_exposure']) / 172800); p = np.array(v[:len(v) // 2 * 2]).reshape(-1, 2); c = np.cos(np.radians(pd))
                    if Poly(np.c_[((p[:, 0] - pr + 180) % 360 - 180) * c, p[:, 1] - pd]).contains_point((0, 0)): res.append(dict(archive=x['collection'], inst=x['instrument_name'], obs=x['observationID'], prod=x['productID'], filt=x['energy_bandpassName'], mjd=tm, exptime=float(x['time_exposure']), cal=x['calibrationLevel'], public=x['dataRelease'][:10], ra=pr, dec=pd))
                return key, res
        except requests.RequestException: pass
        time.sleep(3 + 3 * k)
    return key, 'bad'
todo = [(m, r, d) for m, r, d, e in zip(mjd, ra, de, el) if e > 45]
print('queries', len(todo), flush=True); t0 = time.time()
with ThreadPoolExecutor(4) as p:
    for i, (key, res) in enumerate(p.map(one, todo)):
        if res is None: continue
        if res == 'bad': D['bad'].append(key)
        else:
            D['done'].append(key)
            for q in res: D['rows'][q['archive'] + ':' + q['obs'] + ':' + q['prod']] = q
        if i % 20 == 19: json.dump(D, open(out, 'w')); print(i + 1, len(D['rows']), 'rows', len(D['bad']), 'bad', '%.0f s' % (time.time() - t0), flush=True)
json.dump(D, open(out, 'w')); print('done', len(D['rows']), 'rows', len(D['bad']), 'no answer')
