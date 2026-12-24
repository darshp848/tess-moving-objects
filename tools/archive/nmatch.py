"""Which images of the NOIRLab lists can hold the place. Writes results/archive/noirlab_match.json"""
import json, numpy as np, eph, collections
from astropy.time import Time
R = '../../results/archive/'; L = json.load(open(R + 'noirlab/lists.json')); st = json.load(open(R + 'start_states.json')); o = json.load(open(R + 's17_orbit4.json')); print({k: list(v) for k, v in st.items()} if isinstance(st, dict) else st)
out = []; FOV = dict(decam=1.15, newfirm=.36, mosaic_1_1=.47, mosaic_2=.47, ccd_imager=.75, whirc=.05, flamingos=.13, ccd_spec=.1)
for ob, S, t0 in (('s17', o['state'], o['epoch']), ('p4', (st.get('p4') or st.get('peak4'))['state'], (st.get('p4') or st.get('peak4'))['epoch'])):
    r = [y for x in L if x['object'] == ob for y in x['rows'] if y['ra_center'] is not None and y['dateobs_center']]; jd = Time([y['dateobs_center'].rstrip('Z') for y in r], scale='utc').jd; F = eph.integrate(np.array(S), t0, jd.min() - 5, jd.max() + 5); a, d = (np.ravel(v) for v in eph.sky(F, jd, 'geo'))
    s = np.hypot((np.array([y['ra_center'] for y in r]) - a) * np.cos(np.radians(d)), np.array([y['dec_center'] for y in r]) - d)
    for y, q, aa, dd, j in zip(r, s, a, d, jd):
        if q < FOV.get(y['instrument'], .5): out.append({**y, 'object': ob, 'sep': round(float(q), 3), 'ra': round(float(aa), 4), 'dec': round(float(dd), 4)})
    print(ob, len(r), 'rows')
g = collections.defaultdict(list); [g[(y['object'], y['instrument'], y['dateobs_center'][:19], y['ifilter'][:9] if y['ifilter'] else '', y['exposure'], y['sep'])].append(y['proc_type'] + '/' + y['prod_type']) for y in out]
for k in sorted(g): print(*k, sorted(set(g[k])))
json.dump(out, open(R + 'noirlab_match.json', 'w'), indent=0)
