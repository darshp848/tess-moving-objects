"""Predicted places (reviewer's orbit: joint fit of the record's DECam positions and the TESS track) for DECam exposures, and which are in the Legacy viewer. No pixels."""
import sys, json, re, time, numpy as np, requests; sys.path.insert(0, '/root/work/rev'); import orb
from astropy.time import Time
P = json.load(open('/home/user/tess-moving-objects/results/followup/e_positions.json')); PK = {'p1': 868.5, 'p2': 994.7, 'p3': 1527.8}
E = {l.split()[0]: (l.split()[1], float(l.split()[2])) for l in open('/root/work/rev/exps.txt')}
def mid(im, exp):
    m = re.search(r'c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)', im); y, mo, d, H, M, S = map(int, m.groups()); return Time(f'20{y:02d}-{mo:02d}-{d:02d}T{H:02d}:{M:02d}:{S:02d}', scale='utc').mjd + exp / 2 / 86400
S = requests.Session(); S.headers['User-Agent'] = 'astro-review-client'
def lst(ra, de):
    o = {}
    for y in ('ls-dr11', 'ls-dr10'):
        for a in range(3):
            try:
                s = S.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=y), timeout=(10, 60))
                if s.status_code == 200: break
            except Exception as e: s = None
            time.sleep(4 * (a + 1))
        if s is None or s.status_code != 200: o['FAILED ' + y] = 1; continue
        for c, b, i in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) .*?(c4d_\d{6}_\d{6})' % y, s.text): o.setdefault(i, (y, c, b))
    return o
out = {}
for k in sys.argv[1:]:
    F = json.load(open(f'/root/work/rev/fit13_{k}.json'))[k]; f = orb.Fit(orb.decam_obs(P[k]) + orb.tess_obs(orb.track('s0013_1_3_slow', PK[k])), F['jd0']); f.X = np.array(F['Xj']); f.cov = np.array(F['covj'])
    used = {re.sub(r'\D', '', r[4])[:6] + r[4][6] for r in P[k]}; ims = sorted(E, key=lambda i: mid(i, E[i][1])); mj = np.array([mid(i, E[i][1]) for i in ims]); ob, jd = orb.site_ctio(mj); pr = f.predict(jd, ob); cache = {}
    for i, m, p in zip(ims, mj, pr):
        if p['major'] > 60 or E[i][1] < 30 or E[i][0] == 'Y': continue
        key = (i[4:10], round(p['ra'], 2))
        if key not in cache: cache[key] = lst(p['ra'], p['dec'])
        L = cache[key]; v = L.get(i); fl = [x for x in L if x.startswith('FAILED')]
        p.update(im=i, mjd=float(m), filt=E[i][0], exp=E[i][1], view=v, usedflag=(i[4:10] + E[i][0]) in used); out.setdefault(k, []).append(p)
        print(k, i, '%.5f' % m, E[i][0], E[i][1], 'RA %.5f Dec %.5f' % (p['ra'], p['dec']), 'err %.2f x %.2f PA %.0f' % (p['major'], p['minor'], p['pa']), 'r %.2f' % p['r'], v, 'USED-NIGHT' if p['usedflag'] else '', fl, flush=True)
    json.dump(out, open('/root/work/rev/pred13_%s.json' % k, 'w'))
