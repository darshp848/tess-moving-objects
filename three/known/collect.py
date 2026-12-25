"""Small result files from the work files. collect.py WORK RESULTS"""
import sys, json
from collections import Counter
W, R = sys.argv[1:3]; J = lambda f: json.load(open(f'{W}/{f}.json')); pos = {}
for f in ('ours_pos', 'ours_unn', 'ours_other', 'ours_new'):
    for k, r in J(f).items():
        p = pos.setdefault(k, dict(S_arcsec=r['S_arcsec'], days_not_testable=r['not_testable_days'], lists={}))
        for l, x in r['lists'].items(): p['lists'][l] = dict(kept=len(x['kept']), per_copy=x['kept_per_copy'], copies=x['copies'], names=sorted({c['key'] for c in x['kept']})[:40], close_but_other_motion=[c for c in x['close_but_other_motion'] if c['sep'] < 90])
json.dump(pos, open(R + '/screen_positions.json', 'w'), indent=1)
orb = {}
for f in ('orb_mpc', 'orb_jpl', 'orb_gio'):
    d = J(f)
    for k, r in d['res'].items(): orb.setdefault(k, {})[f[4:]] = dict(listed=d['objects'], kept=r['kept'], per_copy=r['kept_per_copy'], not_testable=r['not_testable'], nearest=[(x['name'], x['sep_deg'], x['arc']) for x in r['nearest'][:3]])
json.dump(orb, open(R + '/screen_orbits.json', 'w'), indent=1)
for f, g in (('pairs2', 'pairs'), ('pairs3', 'pairs_new'), ('pairs_alone', 'pairs_night_alone'), ('pairs19', 'pairs_A19_end_night_left_out'), ('nearest', 'nearest')): json.dump(J(f), open(f'{R}/{g}.json', 'w'), indent=1); print(g, Counter((r['ours'], r['verdict'], r.get('why', '')) for r in J(f)))
