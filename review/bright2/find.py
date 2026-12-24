"""Exposure lists of the Legacy Surveys viewer along the two tracks (rules.txt). At most 6 requests at once."""
import sys, os, re, json, time, requests, numpy as np
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import track
UA = {'User-Agent': 'astro-research-client/1.0'}; OUT = '/home/user/work-r/bright2/out/'
def get(params):
    for k in range(3):
        try:
            r = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=params, headers=UA, timeout=60)
            if r.status_code == 200: return r.text
            if r.status_code == 500: return ''
        except Exception: pass
        time.sleep(3 * (k + 1))
    return None
def name_mjd(n):
    d, t = n.split('_')[1:3]; return Time(f'20{d[:2]}-{d[2:4]}-{d[4:6]}T{t[:2]}:{t[2:4]}:{t[4:6]}', scale='utc').mjd
def one(a):
    name, mjd, ra, de, rad = a; rows = []; fails = 0
    for layer in ('ls-dr10', 'ls-dr11'):
        for cut in (False, True):
            p = dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer)
            if cut: p['cut'] = ''
            t = get(p)
            if t is None: fails += 1; continue
            for r in re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w+) [^<]*</a>,\s*([\d.]+) sec \(x,y ~ (\d+),(\d+)\).*?(c4d_\d{6}_\d{6})', t, re.S):
                rows.append(dict(expnum=int(r[0]), ccd=r[1], filter=r[2], exptime=float(r[3]), x=int(r[4]), y=int(r[5]), name=r[6], layer=layer, cut=cut, mjd_name=name_mjd(r[6])))
    return name, mjd, ra, de, rad, rows, fails
if __name__ == '__main__':
    Q = []
    for name in ('S1', 'S29'):
        place, t = track.model(name)
        for mjd in np.arange(t[0] - 20, t[2] + 20.01, 0.25):
            ra, de, rad, _ = place(mjd); Q.append((name, float(mjd), ra, de, rad))
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, Q))
    allexp = {}; kept = {}; nfail = 0
    for name, mjd, ra, de, rad, rows, fails in R:
        nfail += fails
        for r in rows:
            allexp.setdefault((name, r['expnum']), r)
            if abs(r['mjd_name'] - mjd) <= 3 / 24 + 0.01:
                k = (name, r['expnum'], r['ccd'])
                if k not in kept or abs(r['mjd_name'] - mjd) < abs(kept[k]['mjd_name'] - kept[k]['q_mjd']): kept[k] = dict(r, track=name, q_mjd=mjd, q_ra=ra, q_dec=de, q_rad=rad)
    print('queries', len(Q), 'x 4 lists; failed requests', nfail, '; distinct exposures listed anywhere on the tracks:', len(allexp), '; within 3 h of the queried time:', len(kept))
    for name in ('S1', 'S29'):
        ex = sorted([v for (n, e), v in allexp.items() if n == name], key=lambda v: v['mjd_name']); place, t = track.model(name)
        print(name, 'sector MJD %.2f to %.2f; listed exposures by year:' % (t[0], t[2]), {y: sum(1 for v in ex if v['name'][4:6] == y) for y in sorted(set(v['name'][4:6] for v in ex))})
        near = [v for v in ex if t[0] - 25 < v['mjd_name'] < t[2] + 25]
        print('   listed exposures within 25 days of the sector (any time match):', [(v['name'], v['filter'], v['exptime']) for v in near])
    for k, v in sorted(kept.items(), key=lambda kv: kv[1]['mjd_name']): print('KEPT', v['track'], v['name'], v['expnum'], v['ccd'], v['filter'], v['exptime'], v['layer'], 'cut' if v['cut'] else '', 'dt %.2f h' % ((v['mjd_name'] - v['q_mjd']) * 24), 'x,y', v['x'], v['y'])
    json.dump(dict(kept=list(kept.values()), all=[dict(v, track=n) for (n, e), v in allexp.items()], failed_requests=nfail, n_queries=len(Q)), open(OUT + 'exposures.json', 'w'), indent=0)
