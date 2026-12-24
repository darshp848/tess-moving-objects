"""python s17_2.py ORBIT.json EXP:approx_mid ...   finds the exposure in the viewer list, takes its start time, predicts, hunts."""
import json, sys, pickle, eph, hunt, places, ls1, numpy as np
from astropy.time import Time
o = json.load(open(sys.argv[1])); layer = 'ls-dr10'
for a in sys.argv[2:]:
    if a.startswith('ls-'): layer = a; continue
    k, t = a.split('@'); p = places.places(o, [(t.replace('T', ' '), 'W84')])[0]; L = ls1.listing(p['ra'], p['dec'], layer); m = [l for l in L if l[1] == k]
    if m: p = places.places(o, [(m[0][6] + 2400000.5 + m[0][3] / 172800, 'W84')])[0]; print(k, 'mid', Time(p['jd'], format='jd').iso, 'xy', m[0][4:6], 'exposures', len(L))
    r = hunt.hunt(k, p, layer=layer)
    if r: pickle.dump({a: r[a] for a in ('exp', 'trans', 'inside', 'shifted', 'pl', 'all')}, open(f'{ls1.SP}/s2_{k}.pkl', 'wb')); q = sorted(r['all'], key=lambda q: q['chi2'])[:3]; print('   nearest peaks of any kind:', [(round(x['E'], 2), round(x['N'], 2), round(x['sn'], 1), round(x['chi2'], 1), x['v'][:12]) for x in q])
