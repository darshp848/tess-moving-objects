"""Centroids of the March 2018 pair, the g exposures at the same places, other nights; also 29 Jan first exposure (right CCD)."""
import json, dec
L = dec.exposures(155.10436, -13.68711); print(sorted((k, v[1], v[2]) for k, v in L.items()), flush=True)
J = [('r1', 'c4d_180312_060456', 155.10436, -13.68711), ('r2', 'c4d_180312_062843', 155.10370, -13.68702), ('g1', 'c4d_180312_060258', 155.10442, -13.68712), ('g2', 'c4d_180312_062645', 155.10376, -13.68703)]
out = {}
for n, e, ra, de in J:
    if e not in L: print(n, e, 'not listed at the place'); continue
    try:
        im = dec.Im(L[e][0], L[e][1]); m = im.measure(ra, de, 1.2); m.update(mjd=im.mjd, exp=im.exp, band=im.band); out[n] = m; print(n, e, L[e][1], json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in m.items()}), flush=True)
        if n == 'r1': m2 = im.measure(155.10370, -13.68702, 0.8); print('   r1 image at the r2 place: peak S/N %.1f' % m2['sn_peak'])
        if n == 'r2': m2 = im.measure(155.10436, -13.68711, 0.8); print('   r2 image at the r1 place: peak S/N %.1f' % m2['sn_peak'])
    except Exception as ex: print(n, 'ERROR', str(ex)[:100])
for ra, de in ((155.10436, -13.68711), (155.10370, -13.68702)):
    o, nl = dec.others(ra, de, '180312', maxn=5, rad=1.0); print('other nights at', ra, de, o, flush=True)
im = dec.Im('ls-dr11', 'decam-817040-N27'); m = im.measure(154.52103, -16.49750, 1.5); m['mjd'] = im.mjd; out['29a'] = m; print('29Jan r a', json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in m.items()}))
json.dump(out, open('/root/work/rev2/m18.json', 'w'), default=str)
