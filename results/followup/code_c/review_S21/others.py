"""Step 2: every other listed exposure that covers each measured place. S/N within 1 arcsec of the fixed sky place (the reviewer's measured place)."""
import json, os, time, numpy as np, fetch, measure
from concurrent.futures import ThreadPoolExecutor
P = json.load(open('/home/user/work/fu_review2/pred.json')); M = json.load(open('/home/user/work/fu_review2/measured.json')); L = json.load(open(fetch.W + 'lists.json'))
out = {}; fo = '/home/user/work/fu_review2/others.json'
if os.path.exists(fo): out = json.load(open(fo))
for n, p in P.items():
    m = M.get(n, {})
    if 'ra' not in m: continue
    ra, de = m['ra'], m['dec']; jobs = [(k, e) for k, e in L[n].items() if k != n and f'{n}|{k}' not in out]
    with ThreadPoolExecutor(3) as ex: fs = list(ex.map(lambda j: fetch.cut(j[1]['chip'], ra, de, 'o_' + n), jobs))
    for (k, e), f in zip(jobs, fs):
        if f is None: out[f'{n}|{k}'] = dict(fail='no file'); continue
        try: r = measure.measure(f, ra, de, e['band'], n, full=True)
        except Exception as x: r = dict(fail=repr(x)[:150])
        r.update(band=e['band'], dt_days=e['mjd'] - p['mjd']); out[f'{n}|{k}'] = r
        print(time.strftime('%H:%M:%S', time.gmtime()), n, k, e['band'], 'dt %.2f d' % r['dt_days'], r.get('fail', ''), 'SN1 %.1f SN3 %.1f depth %.2f fwhm %.2f' % tuple(r.get(q, np.nan) for q in ('sn_1arcsec', 'sn_3arcsec', 'depth5', 'star_fwhm_arcsec')), flush=True)
        json.dump(out, open(fo, 'w'), indent=0)
        try: os.remove(f)
        except OSError: pass
print('done')
