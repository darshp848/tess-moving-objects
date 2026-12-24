"""Legacy Surveys viewer: exposures that hold the predicted place (lists only, no pixels). Resumable."""
import sys, json, re, time, numpy as np, requests
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
fit = sys.argv[1] if len(sys.argv) > 1 else 'tess2+2018+sep17'; out = O.W / 'ls_list.json'
F = json.load(open(O.W / 'fits0.json'))[fit]; s = np.array(F['s'])
mjd = np.arange(56100., 60700., 2.); jd, ob = O.obs_site(mjd, None); tn, S = O.propagate(s, jd.min() - 3, jd.max() + 3); ra, de, _ = O.sky(tn, S, jd, ob); ra, de = ra[:, 0], de[:, 0]
su = O.sun(jd) - ob; u = np.c_[np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]; el = np.degrees(np.arccos((u * su).sum(1) / np.linalg.norm(su, axis=1)))
D = json.load(open(out)) if out.exists() else dict(done=[], rows={}, bad=[])
H = {'User-Agent': 'research-client/1.0'}
def one(a):
    m, r, d, layer = a; key = f'{layer}:{m:.0f}'
    if key in D['done']: return key, None
    for k in range(5):
        try:
            t = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{r:.5f}', dec=f'{d:.5f}', layer=layer), headers=H, timeout=(10, 60))
            if t.status_code == 500: return key, []
            if t.ok:
                rows = re.findall(r'/viewer/ccd/%s/([\w-]+)\.xhtml[^>]*>(\w+) (\w+) (\d+) (\w+)</a>, ([\d.]+) sec.*?\(([^ ]+) \[(\d+)\]\).*?MJD ([\d.]+)\)' % re.escape(layer), t.text, re.S)
                return key, [dict(ccd=q[0], cam=q[1], filt=q[2], expnum=int(q[3]), chip=q[4], exptime=float(q[5]), file=q[6].split('/')[-1], mjd=float(q[8]), layer=layer) for q in rows if abs(float(q[8]) - m) <= 1.2]
        except requests.RequestException: pass
        time.sleep(2 + 2 * k)
    return key, 'bad'
todo = [(m, r, d, layer) for m, r, d, e in zip(mjd, ra, de, el) if e > 50 for layer in ('ls-dr10', 'ls-dr11')]
print('queries', len(todo), flush=True); t0 = time.time()
with ThreadPoolExecutor(6) as p:
    for i, (key, res) in enumerate(p.map(one, todo)):
        if res is None: continue
        if res == 'bad': D['bad'].append(key)
        else:
            D['done'].append(key)
            for q in res: D['rows'][q['layer'] + ':' + q['ccd']] = q
        if i % 100 == 99: json.dump(D, open(out, 'w')); print(i + 1, len(D['rows']), 'rows', len(D['bad']), 'bad', '%.0f s' % (time.time() - t0), flush=True)
json.dump(D, open(out, 'w')); print('done', len(D['rows']), 'rows', len(D['bad']), 'no answer')
