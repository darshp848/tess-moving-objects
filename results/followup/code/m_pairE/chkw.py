"""chkw.py KEY: sources inside the wide region that were rejected for width or brightness alone: are they there on other nights?"""
from look6 import *
L = [q for v in json.load(open(f'/home/user/pairE_data/res6_{KEYS[0]}.json')).values() if isinstance(v, dict) for q in v['inside'] if q['why'] and q['why'][0] in ('width', 'mag')]
for q in L: q['w0'] = list(q['why']); q['why'] = []
others(L); fx = [q for q in L if q['why'] == ['there on other nights']]; print(KEYS[0], 'rejected for width or brightness alone:', len(L), '| there on other nights', len(fx), '| left', len(L) - len(fx))
for q in L:
    if q not in fx: print('   E %.1f N %.1f S/N %.1f mag %.2f width %.2f flag %d cat %.1f' % (q['e'], q['n'], q['sn'], q['mag'], q['w'], q['flag'], q['cat']), q['w0'], q['why'], sorted(q['v'], reverse=True)[:3], 'RA %.6f Dec %.6f' % (q['ra'], q['dec']))
