"""Ground orbits of our objects from the branches that made them -> data/ground_orbits.json (barycentric ICRF state, JD TDB)."""
import json, subprocess
g = lambda b, f: json.loads(subprocess.check_output(['git', 'show', f'origin/{b}:{f}'], cwd='../..')); R = 'results/followup/'
a = {'A2': ('archive-hunt', 'results/archive/s17_orbit8.json'), 'A3': ('archive-hunt', 'results/archive/peak4_orbit3.json'), 'A4': ('survey-d', R + 's7_1_3_1666_1977_orbit.json'), 'A5': ('fable-followup', R + 's0007_1_4_784_1742_F.json'),
     'A6': ('survey-d', R + 's6_1_4_960_1072.json'), 'A7': ('methods', R + 'peak2_years.json'), 'A8': ('lead', R + 's2peak_orbit.json'), 'A9': ('lead', R + 's11peak_orbit.json'), 'A10': ('fable-followup-2', R + 's0017_1_4_1315_548_fit_G.json'), 'A11': ('survey-e', R + 's0018_867_1974_ztf.json')}
o = {}
for k, (b, f) in a.items():
    j = g(b, f); j = j[-1]['fit'] if k == 'A11' else j.get('orbit_G') or j.get('all') or (j['orbit'] if k == 'A6' else j)
    s = next(j[x] for x in ('state', 'barycentric_icrf_state', 'barycentric_icrf_state_au_auday', 'best_barycentric_icrf') if x in j); e = next(j[x] for x in ('epoch', 'jd', 'epoch_jd_tdb', 'epoch_mjd_tdb') if x in j); e += 2400000.5 if e < 1e5 else 0; o[k] = dict(state=s, epoch=e, src=f'{b}:{f}')
json.dump(o, open('../data/ground_orbits.json', 'w'), indent=1)
