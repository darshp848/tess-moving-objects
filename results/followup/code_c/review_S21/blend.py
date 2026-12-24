"""Step 2b: forced flux at the exact predicted place (no peak search) in the target image and in every other listed image of the place.
flux [nanomaggy] = S/N at the pixel / 5 * 10**(-0.4*(depth5-22.5)); error = flux / (S/N). Stamps saved for the picture. Usage: blend.py name [name ...]"""
import json, os, sys, time, numpy as np, fetch, measure
P = json.load(open('/home/user/work/fu_review2/pred.json')); L = json.load(open(fetch.W + 'lists.json')); fo = '/home/user/work/fu_review2/forced.json'
out = json.load(open(fo)) if os.path.exists(fo) else {}
for n in sys.argv[1:]:
    p = P[n]; ra, de = p['ra'], p['dec']
    for k, e in L[n].items():
        f = fetch.cut(e['chip'], ra, de, 'b_' + n, hw=450)
        if f is None: continue
        try: r = measure.measure(f, ra, de, e['band'], n, full=True, stamp=f'{n}__{k}')
        except Exception as x: r = dict(fail=repr(x)[:150])
        if 'sn_at_place' in r and 'depth5' in r:
            u = 10 ** (-0.4 * (r['depth5'] - 22.5)) / 5; r.update(flux_nmgy=r['sn_at_place'] * u, flux_err=u)
        r.update(band=e['band'], dt_days=e['mjd'] - p['mjd']); out[f'{n}|{k}'] = r
        print(time.strftime('%H:%M:%S', time.gmtime()), n, k, e['band'], 'dt %8.2f' % r['dt_days'], r.get('fail', ''), 'SN at place %.1f SN1 %.1f flux %.2f +- %.2f nmgy depth %.2f' % tuple(r.get(q, np.nan) for q in ('sn_at_place', 'sn_1arcsec', 'flux_nmgy', 'flux_err', 'depth5')), flush=True)
        json.dump(out, open(fo, 'w'), indent=0); os.remove(f)
