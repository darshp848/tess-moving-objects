"""Other nights for every source of S/N 5 or more. Writes others.json (chips per sky place, probes, Pan-STARRS, survey catalogue)."""
import sys, os, json, re, time, csv, io, html
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
import measure2_wide as M, fetch
B = os.path.dirname(os.path.abspath(__file__)); M.S = B
res = json.load(open(B + '/measured.json')); L = {e['id']: e for e in json.load(open(B + '/list.json'))}
# R07 lies on the edge of its chip: run once from a point 40 px inside, keep only sources within the region
f7 = B + '/r07_edge.json'
if not os.path.exists(f7):
    e = dict(L['R07']); im = M.fits.open(B + '/img/%s.image.fits' % e['name']); w = M.WCS(im[1].header)
    ra, dec = w.all_pix2world(45, 2761, 0); r = M.run(dict(e, ra=float(ra), dec=float(dec)))
    r['sources'] = [s for s in r['sources'] if np.hypot((s['ra'] - e['ra']) * np.cos(np.radians(e['dec'])), s['dec'] - e['dec']) * 3600 <= 10.5]
    json.dump(r, open(f7, 'w'), indent=1); print('R07 edge', r['limit_3p5_mag'], r['sources'], flush=True)
r7 = json.load(open(f7)); todo = []
for r in res:
    if r['id'] == 'R07': r = r7
    for s in r['sources']:
        if s['sn'] >= 5: todo.append((r, s))
def get(u, **k):
    for t in range(5):
        try:
            q = requests.get(u, headers=fetch.H, timeout=90, **k)
            if q.status_code == 200: return q
            print(u[:60], q.status_code, flush=True)
        except Exception as ex: print(repr(ex)[:100], flush=True)
        time.sleep(4 * 2 ** t)
def expo(a):
    r, s = a; q = get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=s['ra'], dec=s['dec'], layer='ls-dr11'))
    if q is None: return []
    c = re.findall(r'>decam (\w+) (\d+) (\w+)</a>, ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?MJD ([\d.]+)\)', q.text, re.S)
    return [dict(band=x[0], name='decam-%s-%s' % (x[1], x[2]), chip=x[2], sec=float(x[3]), x=int(x[4]), y=int(x[5]), mjd=float(x[6])) for x in c]
def ps1(s):
    o = {}
    for k in ('stack', 'mean'):
        q = get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/%s.csv' % k, params=dict(ra=s['ra'], dec=s['dec'], radius=2 / 3600.))
        if q is None: o[k] = 'query failed'; continue
        o[k] = [{a: x.get(a) for a in ('raStack', 'decStack', 'raMean', 'decMean', 'nDetections', 'gPSFMag', 'rPSFMag', 'iPSFMag', 'zPSFMag', 'gMeanPSFMag', 'rMeanPSFMag', 'iMeanPSFMag') if x.get(a)} for x in csv.DictReader(io.StringIO(q.text))]
    return o
def lscat(s):
    d = 4 / 3600.; c = np.cos(np.radians(s['dec']))
    q = get('https://www.legacysurvey.org/viewer/ls-dr10/1/cat.json', params=dict(ralo=s['ra'] - d / c, rahi=s['ra'] + d / c, declo=s['dec'] - d, dechi=s['dec'] + d))
    try: j = q.json()
    except Exception as ex: return 'query failed'
    return j
if __name__ == '__main__':
    with ThreadPoolExecutor(2) as p: ex = list(p.map(expo, todo))
    with ThreadPoolExecutor(2) as p: ps = list(p.map(lambda a: ps1(a[1]), todo))
    with ThreadPoolExecutor(2) as p: ls = list(p.map(lambda a: lscat(a[1]), todo))
    out = []
    for (r, s), e, q, l in zip(todo, ex, ps, ls):
        out.append(dict(id=r['id'], band=r['band'], utc=r['utc_mid'], s=s, chips=e, ps1=q, ls=l))
        t = Time(r['utc_mid']).mjd; ok = [c for c in e if abs(c['mjd'] - t) > 0.6]
        print(r['id'], r['band'], s['ra'], s['dec'], s['sn'], s['mag_gaiaG_scale'], 'chips', len(e), 'other', sorted([(c['band'], int(c['mjd']), c['sec'], c['name']) for c in ok])[:14], '\n    PS1', q, '\n    LS', str(l)[:700], flush=True)
    json.dump(out, open(B + '/others.json', 'w'), indent=1)
