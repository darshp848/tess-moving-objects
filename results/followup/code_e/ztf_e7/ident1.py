"""Which catalogued orbits resemble the fitted orbit, where the orbit is in later TESS sectors, and its geocentric places."""
import sys, gzip; from e7 import *
nm, st = sys.argv[1], sys.argv[2]; o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / f'stage_{st}.pkl', 'rb')); r = np.random.default_rng(0); k = np.r_[S['chain_z'].argmax(), r.choice(len(S['chain']), 199)]; q = orbit.pack(S['frame'], S['chain'][k], S['chain_z'][k]); el = {a: float(v[0]) for a, v in q['el'].items()}; print('best', {a: round(v, 4) for a, v in el.items()})
d = lambda a, b: abs((a - b + 180) % 360 - 180); n = 0; hit = []
def test(name, a, e, i, O, w, extra):
    s = np.sqrt(((a - el['a']) / 3)**2 + ((e - el['e']) / .1)**2 + (((i - el['i'])) / 1.)**2 + (d(O, el['node']) / 3)**2)
    if s < 2: hit.append((round(float(s), 2), name, a, e, i, O, w, *extra))
with gzip.open(W + 'cache/MPCORB.DAT.gz', 'rt', encoding='latin1') as fh:
    for l in fh:
        try: w, O, i, e, a = [float(l[p:s]) for p, s in ((37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]
        except ValueError: continue
        n += 1; test(l[166:194].strip(), a, e, i, O, w, (l[8:13].strip(), 'U', l[105], l[127:136].strip()))
m = 0
for x in json.load(open('/root/work/kd/supp.json')):
    m += 1
    if None not in (x['a'], x['e'], x['i'], x['node'], x['peri']): test(x['name'] + ' (reported)', x['a'], x['e'], x['i'], x['node'], x['peri'], (x.get('H'), x.get('src')))
print('orbits compared: MPC', n, 'reported', m, '; similar in a, e, i and node:', sorted(hit)[:12])
T = q['jd'][0]; O = orbit.Orbits(q['bary'], q['jd'], T - 3400, T + 2950, h=8.)
from astropy.time import Time
for ts in ('2010-01-20', '2014-01-20', '2017-01-20', '2019-01-20', '2025-01-28', '2026-12-25'):
    jj = Time(ts + 'T00:00:00').tdb.jd; ob = (known.eph()[0, 3].compute(jj) + known.eph()[3, 399].compute(jj)) / known.AU; u, dl, rr = O.seen(jj, ob); a_, d_ = known.unit2sky(u); print(ts, 'geocentre RA %.5f Dec %.5f' % (a_[0], d_[0]), 'sd arcsec %.2f %.2f' % (a_.std() * np.cos(np.radians(d_[0])) * 3600, d_.std() * 3600), 'r %.2f delta %.2f' % (rr[0], dl[0]))
P = {**S, **{k_: q[k_] for k_ in ('jd', 'bary', 'el', 'delta')}}
P['Rsun'] = .984
for s in map(int, sys.argv[3:] or (34, 61, 88)): print('sector', s, [{k_: v[k_] for k_ in ('sector', 'cam', 'ccd', 'frac', 'x', 'y')} for v in orbit.predict(P, [s], log=None)], flush=True)
