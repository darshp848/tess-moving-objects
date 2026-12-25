"""Small result files from the work files, and a summary to read. collect.py WORK RESULTS"""
import sys, os, json
from collections import Counter
W, R = sys.argv[1:3]; os.makedirs(R, exist_ok=True); J = lambda f: json.load(open(f'{W}/{f}.json')); D = lambda x, f: json.dump(x, open(f'{R}/{f}.json', 'w'), indent=1, default=float); F = ('ours', 'list', 'name', 'n', 'arc_days', 'verdict', 'why', 'first_verdict', 'screen_sep', 'nights_far_outside', 'our_place_misses_by_deg', 'listed_orbit_misses_our_images_deg', 'listed_distance_au', 'rms_alone', 'rms_joint', 'ours_max_sigma', 'ours_chance', 'converged', 'el_alone')
slim = lambda P: [{k: r[k] for k in F if k in r} for r in P]
def dump(P, f): open(f'{R}/{f}.json', 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in slim(P)) + '\n]\n')
pos = {}
for k, r in J('pos').items(): pos[k] = dict(S_arcsec=r['S_arcsec'], days_not_testable=r['not_testable_days'], lists={l: dict(kept=len(x['kept']), per_copy=x['kept_per_copy'], copies=x['copies'], names=sorted({c['key'] for c in x['kept']})[:12], number_of_names=len({c['key'] for c in x['kept']}), close_but_other_motion=[c for c in x['close_but_other_motion'] if c['sep'] < 90]) for l, x in r['lists'].items()})
D(pos, 'screen_positions'); orb = {}
for f in ('orb_mpc', 'orb_jpl', 'orb_gio'):
    d = J(f)
    for k, r in d['res'].items(): orb.setdefault(k, {})[f[4:]] = dict(listed=d['objects'], kept=r['kept'], per_copy=r['kept_per_copy'], not_testable=r['not_testable'], nearest=[(x['name'], x['sep_deg'], x['arc']) for x in r['nearest'][:3]])
D(orb, 'screen_orbits'); w = J('wide'); wk = {}
for k, r in w.items(): wk[k] = dict(region=r['region'], elements_minus3_to_3_sigma=r['elements'], lists={l: dict(kept=len(x['kept']), per_copy=x['kept_per_copy'], range_of_copies=x['kept_per_copy_range'], copies=x['copies'], inside_with_other_motion=x['inside_other_motion'], inside_per_copy=x['inside_per_copy'], names=sorted({c['key'] for c in x['kept']})[:60]) for l, x in r['lists'].items()})
D(wk, 'wide_screen'); D(J('wide_fit'), 'wide_isolated_tracklets_joint_fits')
for f in ('pairs', 'wide_pairs', 'nearest'): dump(J(f), f)
for f in ('left_pairs',):
    if os.path.exists(f'{W}/{f}.json'): dump(J(f), f)
for f in ('own', 'region', 'comets', 'leave_out', 'planted_sum'): D(J(f), f)
for k, r in pos.items(): print(k, 'first screen', {l: (x['kept'], round(x['per_copy'], 2)) for l, x in r['lists'].items()}, '| orbits', {l: (len(x['kept']), x['per_copy'], x['not_testable']) for l, x in orb[k].items()})
for k, r in wk.items(): print(k, 'wide screen', {l: (x['kept'], round(x['per_copy'], 2)) for l, x in r['lists'].items()})
for f in ('pairs', 'wide_pairs', 'nearest', 'left_pairs'):
    if os.path.exists(f'{W}/{f}.json'):
        P = J(f); print(f, dict(Counter((r['ours'], r['list'], r['verdict'], r.get('why', '')) for r in P)))
        for r in P:
            if r['verdict'] != 'DIFFERENT': print('   ', {k: r.get(k) for k in ('ours', 'list', 'name', 'n', 'arc_days', 'verdict', 'why', 'rms_alone', 'rms_joint', 'ours_max_sigma', 'ours_chance', 'listed_orbit_misses_our_images_deg')})
for k, r in J('own').items(): print(k, 'all orbits at our own date: within 60 arcsec', len(r['within_60arcsec']), 'like motion within 0.1 deg', len(r['like_motion_within_01deg']), 'poor orbits, like motion, within 1 deg', [x['name'] for x in r['like_motion_poor_orbits_within_1deg']], 'nearest', r['nearest'][0]['name'], r['nearest'][0]['sep_arcsec'])
