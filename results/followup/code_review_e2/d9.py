"""Claim 1 pixels: tests T1, T2 and re-measurement of the used positions. d9.py test|used"""
import sys, json, os, dec
T = {'test': [('T1 26Jan z', 'ls-dr11', 'decam-815947-S18', 154.63942, -16.48725, 1.0, '190126'),
              ('T2 23Feb z a', 'ls-dr11', 'decam-826554-S30', 153.37126, -16.45527, 1.5, '190223'),
              ('T2 23Feb z b', 'ls-dr11', 'decam-826578-S4', 153.37012, -16.45513, 1.5, '190223')],
     'used': [('28Jan r', 'ls-dr11', 'decam-816646-N2', 154.56198, -16.49434, 1.5, '190128'),
              ('29Jan r a', 'ls-dr11', 'decam-817040-N28', 154.52103, -16.49750, 1.5, '190129'),
              ('29Jan r b', 'ls-dr11', 'decam-817041-S25', 154.52100, -16.49742, 1.5, '190129'),
              ('16Feb i', 'ls-dr10', 'decam-823875-S15', 153.70530, -16.49079, 1.5, '190216')]}[sys.argv[1]]
out = []
for n, lay, c, ra, de, rad, night in T:
    try:
        im = dec.Im(lay, c); m = im.measure(ra, de, rad); m.update(name=n, mjd=im.mjd, band=im.band, exp=im.exp, zp=im.zp); print(n, json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in m.items()}), flush=True)
        o, nl = dec.others(ra, de, night, maxn=5, rad=1.0 if rad < 1.5 else 2.0); print('   other nights (image, band, peak S/N in radius, S/N at place, depth):', o, 'listed', nl, flush=True); m['others'] = o; out.append(m)
    except Exception as e: print(n, 'ERROR', str(e)[:200], flush=True)
json.dump(out, open('/root/work/rev2/d9_%s.json' % sys.argv[1], 'w'), default=str)
