"""ZTF exposure list from IRSA itself along the predicted path (lists only, no pixels). Resumable."""
import sys, json, csv, io, time, numpy as np, requests
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from concurrent.futures import ThreadPoolExecutor
fit = sys.argv[1] if len(sys.argv) > 1 else 'tess2+2018+sep17'; out = O.W / 'ztf_list.json'
F = json.load(open(O.W / 'fits0.json'))[fit]; s = np.array(F['s'])
mjd = np.arange(58190., 61030., 6.); jd, ob = O.obs_site(mjd, 'ztf'); tn, S = O.propagate(s, jd.min() - 3, jd.max() + 3); ra, de, _ = O.sky(tn, S, jd, ob); ra, de = ra[:, 0], de[:, 0]
su = O.sun(jd) - ob; u = np.c_[np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]; el = np.degrees(np.arccos((u * su).sum(1) / np.linalg.norm(su, axis=1)))
D = json.load(open(out)) if out.exists() else dict(done=[], rows={}, bad=[])
def one(a):
    m, r, d = a; key = f'{m:.0f}'
    if key in D['done']: return key, None
    for k in range(8):
        try:
            t = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{r:.5f},{d:.5f}', ct='csv'), headers={'User-Agent': 'research-client/1.0'}, timeout=(10, 90))
            if t.ok and 'obsjd' in t.text:
                return key, [x for x in csv.DictReader(io.StringIO(t.text)) if abs(float(x['obsjd']) - 2400000.5 - m) <= 3.01]
        except requests.RequestException: pass
        time.sleep(2 + 2 * k)
    return key, 'bad'
todo = [(m, r, d) for m, r, d, e in zip(mjd, ra, de, el) if e > 70]
print('queries', len(todo), flush=True); t0 = time.time()
with ThreadPoolExecutor(5) as p:
    for i, (key, res) in enumerate(p.map(one, todo)):
        if res is None: continue
        if res == 'bad': D['bad'].append(key)
        else:
            D['done'].append(key)
            for x in res:
                im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"
                D['rows'][im] = dict(image=im, mjd=float(x['obsjd']) - 2400000.5, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']), seeing=float(x['seeing']), infobits=int(x['infobits']))
        if i % 20 == 19: json.dump(D, open(out, 'w')); print(i + 1, len(D['rows']), 'rows', len(D['bad']), 'bad', '%.0f s' % (time.time() - t0), flush=True)
json.dump(D, open(out, 'w')); print('done', len(D['rows']), 'rows', len(D['bad']), 'no answer')
