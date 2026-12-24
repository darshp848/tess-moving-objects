"""Rule T7b (iii) for the night MJD 55507: the same sky place in Pan-STARRS warps of other nights (all g r i z warps of that skycell)."""
import json, os, sys, time, numpy as np, ps1
k = int(sys.argv[1]) if len(sys.argv) > 1 else 55507
Pl = json.load(open(ps1.W + 'ps1_places_peak4.json')); L = Pl['L']; ii = [i for i, x in enumerate(L) if int(np.floor(x['mjd'] - .4)) == k]; ra = [Pl['ra'][i] for i in ii]; de = [Pl['de'][i] for i in ii]
r = ps1.S.get(ps1.URL + '/cgi-bin/ps1filenames.py', params=dict(ra=f'{ra[0]:.5f}', dec=f'{de[0]:.5f}', type='warp'), timeout=(10, 90)); rows = [l.split() for l in r.text.strip().split('\n')[1:]]
O = [dict(projcell=int(l[0]), subcell=int(l[1]), filt=l[4], mjd=float(l[5]), type=l[6], file=l[7]) for l in rows if l[4] in ps1.COL and abs(float(l[5]) - L[ii[0]]['mjd']) > 1.]
print('night', k, 'place', ra[0], de[0], 'other-night warps listed', len(O), flush=True); a = b = 0.; n = 0; vals = []
for x in O:
    st = ps1.process(x, ra[0], de[0], f'other{k}'); f = ps1.P + f"other{k}_{x['file'].split('/')[-1]}.npz"; z = dict(np.load(f))
    if 'fail' in z or not .5 <= float(z['n']) <= 2.: continue
    for r_, d_ in zip(ra, de):
        p, q = ps1.read(z, np.array([r_]), np.array([d_]), x['filt'])
        if q[0] > 0: a += p[0]; b += q[0]; n += 1; vals.append((x['filt'], round(x['mjd'], 2), round(float(p[0] / np.sqrt(q[0])), 2)))
res = dict(night=k, warps_listed=len(O), reads=n, sn_sum=float(a / np.sqrt(b)) if b > 0 else None, expected_if_fixed_source_r22p27=float(10 ** (-.4 * (22.27 - 25)) * np.sqrt(b)) if b > 0 else None, single=vals)
print(res); json.dump(res, open(f't7_ps1_other_{k}.json', 'w'), indent=1)
