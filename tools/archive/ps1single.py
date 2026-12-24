"""Every Pan-STARRS warp alone. python ps1single.py s17|p4 DIR OUT NCTRL PART NPART. Rule: RULES.txt"""
import sys, json, numpy as np, night, ps1nights_lib as L; from astropy.time import Time
nm, d, out = sys.argv[1:4]; nc, part, npart = map(int, sys.argv[4:7]); R0 = '../../results/archive/'; L.setup(nm, R0 + ('s17_orbit5.json' if nm == 's17' else 'peak4_orbit.json')); N = sorted({e['night'] for e in json.load(open(d + '/list.json'))}); R = []
ok = lambda o: 'sn' in o and o['sn'] >= 5 and o['chi2'] <= 5.99 and abs(o['width_ratio'] - 1) < (.4 if o['sn'] < 8 else .3)
for n in N[part::npart]:
    I = L.load(d, n)
    if not I: continue
    for im in I:
        try: o, st, k = night.run(f'{n}', [im], .25, verbose=0)
        except Exception as x: R.append(dict(night=n, image=im['name'], result=repr(x)[:120])); continue
        o['image'] = im['name']; o['pass'] = bool(ok(o)); o['utc'] = Time(o['jd_mid'], format='jd').iso if 'jd_mid' in o else ''
        if 'sn' in o and 'inj' in o: a, dd, C, dm = night.place(o['jd_mid'], 'F51'); r, q = (float(v) for v in night.tan(a, dd, o['dE'], o['dN'])); o.update(ra=r, dec=q, sig=[float(np.hypot(max(v, .42 * o['fwhm'] / max(o['sn'], 3) * .8), .02)) for v in o['inj'][:2]])
        R.append(o); print(n, im['name'], o.get('utc', '')[:19], 'exp %.1f' % o.get('expected', 0), 'S/N %.1f' % o.get('sn', 0), 'E %.2f N %.2f' % (o.get('dE', 0), o.get('dN', 0)), 'width %.2f' % o.get('width_ratio', 0), 'PASS' if o['pass'] else '', o.get('result', ''), flush=True); json.dump(R, open(out + f'.{part}', 'w'), default=float)
json.dump(R, open(out + f'.{part}', 'w'), default=float); print('done', flush=True)
