"""Writes arcs/RESULT.md: text by hand, tables from the data files."""
import json, pred
R = pred.R; P = json.load(open(R / 'positions.json')); O = {o: json.load(open(R / f'work/{o}_orbit.json')) for o in ('A13', 'A19', 'A32', 'A5', 'A27', 'A2', 'A24')}; F = json.load(open(R / 'work/A19_fits.json'))
A = json.load(open(R / 'work/A19_asteroids.json')); ast = [(i, a) for i, v in A.items() for a in v['measured'] if a['sn'] > 8 and abs(a['across']) < 1]
def worst(o, w): g = max(O[o][w]['groups'], key=lambda g: g['shift_3sigma_arcsec']); return f"{g['shift_3sigma_arcsec']:.1f} ({g['group'][:10]})"
T = open(R / 'code/result_text.md').read(); L = []
for o in ('A19', 'A32', 'A5', 'A24'):
    for p in P[o]['positions']: L.append(f"| {o} | {p['image']} | {p['utc_mid'][:19]} | {p['ra_deg']:.7f} | {p['dec_deg']:+.7f} | {p['rms_ra']:.2f}, {p['rms_dec']:.2f} | {p['band']} {p['mag']} | {p['sn']} / {p.get('code2_sn')} | {p['miss_from_old_orbit'][0]:+.2f}, {p['miss_from_old_orbit'][1]:+.2f} | {max(p['error_of_old_orbit']):.2f} | {p['code2_dra']:+.3f}, {p['code2_ddec']:+.3f} |")
T = T.replace('@POSITIONS@', '\n'.join(L)); L = []
for o in O:
    a, b = O[o]['old'], O[o]['old + new']; e = lambda q: f"{q['elements']['a'][0]:.3f} +- {q['elements']['a'][1]:.3f}"; r = lambda q: f"{q['range_3sigma']['a'][0]:.2f} to {q['range_3sigma']['a'][1]:.2f}"; n = b['positions'] > a['positions']
    for nm, q, w in (('old', a, 'old'),) + ((('with the added', b, 'old + new'),) if n else ()): L.append(f"| {o} | {nm} | {q['positions']}, {q['nights']} | {q['first'][:7]} to {q['last'][:7]} | {q['chi2']:.1f} / {q['dof']} | {q['chance']:.2f} | {e(q)} | {r(q)} | {q['elements']['e'][0]:.5f} | {q['elements']['i'][0]:.3f} | {q['elements']['q'][0]:.3f} | {worst(o, w)} |")
T = T.replace('@ORBITS@', '\n'.join(L)); L = []
for o in O:
    q = O[o]['old + new']; m = q['april_2027']; a = O[o]['old']['april_2027']; L.append(f"| {o} | {m['ra']:.4f} | {m['dec']:+.4f} | {a['err'][0]:.2f}, {a['err'][1]:.2f} | {m['err'][0]:.2f}, {m['err'][1]:.2f} |")
T = T.replace('@APRIL@', '\n'.join(L)); L = []
for o in ('A19', 'A13', 'A32', 'A5', 'A24', 'A27', 'A2'):
    d = json.load(open(R / f'work/{o}_exposures.json')); d = d if isinstance(d, list) else d['exposures']
    for r in d:
        if any(k in str(r['status']) for k in ('listed', 'cannot', 'not reachable', 'reported', 'not opened', 'not usable', 'left out', 'off the', 'known', 'failed before', 'test only', 'in a gap', 'not searched', 'outside', 'not reached')): continue
        ms = r.get('measured_sn', r.get('measured_sn_or_limit')); lim = r.get('limit_5sigma'); L.append(f"| {o} | {r['utc'][:16]} | {r['telescope']} | {r['id']} | {r['band']} | {'' if ms is None else ms} | {'' if lim is None else lim} | {r['status']} | {r['reason']} |")
T = T.replace('@OPENED@', '\n'.join(L)); T = T.replace('@AST@', f"A19, {len(ast)} asteroids in {len({i.split('-')[1] for i, a in ast})} exposures of 2013, 2014, 2015 (two) and 2019, on other chips: " + ', '.join(f"{a['time_error_s']:+.0f}" for i, a in ast) + ' s; none is more than 0.08 arcsec from its place at JPL (`work/A19_asteroids.json`)'); open(R / 'RESULT.md', 'w').write(T); print(len(T), len(L)); import collections; print(collections.Counter(x.split('|')[1] + x.split('|')[8] for x in L))
