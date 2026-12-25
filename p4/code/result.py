"""p4/RESULT.md from code/head.md and the tables."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)) + '/'; P = json.load(open(H + '../positions.json'))['A36']['positions']; O = json.load(open(H + '../orbits.json'))['objects']['A36']; Q = json.load(open(H + '../left_out.json')); t = open(H + 'head.md').read(); r = {x['utc'][:19]: x for x in O['residuals_arcsec']}
T = ['| Middle, UTC | Station | Image, band | RA | Dec | Error | S/N, first and second | Second minus first | Minus orbit | |', '|---|---|---|---|---|---|---|---|---|---|']
for p in P: x = r.get(p['utc_mid'][:19]); T.append(f"| {p['utc_mid'][:19].replace('T', ' ')} | {p['stn']} | {p['image']}, {p['band']} | {p['ra_deg']:.6f} | {p['dec_deg']:+.6f} | {p['rms_ra']:.2f}, {p['rms_dec']:.2f} | {p['sn'][0]:.1f}, {p['sn'][1]:.1f} | {p['second_minus_first_arcsec'][0]:+.3f}, {p['second_minus_first_arcsec'][1]:+.3f} | {x['east']:+.2f}, {x['north']:+.2f} | {p['note']} |")
A, B = O['splits'], O['layup']; f = lambda k, d: f"{B[k]:.{d}f}"; s = B['sigma']; pl = O['place_2027_02_01']
E = ['| | |', '|---|---|', f"| Positions, nights | {O['positions']}, {O['nights']} |", f"| First, last | {O['first'][:10]}, {O['last'][:10]} |", f"| Epoch (JD TDB) | {O['epoch_jd_tdb']} |", f"| a (au) | {f('a_au', 4)} +- {s['a_au']:.1g} |", f"| e | {f('e', 5)} +- {s['e']:.1g} |", f"| i (deg) | {f('i_deg', 4)} +- {s['i_deg']:.1g} |", f"| q (au) | {f('q_au', 4)} +- {s['q_au']:.1g} |", f"| node, perihelion direction, mean anomaly (deg) | {f('node_deg', 4)}, {f('peri_deg', 4)}, {f('M_deg', 4)} |", f"| distance from the Sun at the epoch (au) | {f('distance_from_sun_au', 3)} |", f"| chi-square, degrees of freedom, chance | {B['chi2']:.1f}, {B['dof']}, {B['chance']:.2f} |", f"| largest residual (sigma); rms per axis (arcsec) | {B['largest_residual_sigma']:.2f}; {B['rms_arcsec']:.3f} |", f"| largest difference between the two orbit programs (arcsec) | {O['largest_difference_of_places_arcsec']} |", f"| place on 1 February 2027, from the Earth's center | {pl['ra_deg']:.5f} {pl['dec_deg']:+.5f}, 1 sigma {pl['err_long_axis_arcsec']:.2f} arcsec |"]
R = ['| Rule | |', '|---|---|'] + [f"| {k} | {'yes' if v is True else '**no**' if v is False else v} |" for k, v in O['rules'].items()]
G = ['| Group of nights | Could shift (3 sigma), arcsec; limit 10 | Chi-square rises after a shift of 10 arcsec by; needed 9 |', '|---|---|---|'] + [f"| {g['group']} | {g['linear_largest_shift_3sigma_arcsec']:.2f} | {g['least_rise_of_chi2_after_10_arcsec']:,.0f} |" for g in O['groups']]
N = ['| Night left out | Miss, arcsec | Error of the prediction from the other nights |', '|---|---|---|'] + [f"| {z['left_out']} | {z['miss']:.2f} | {z['pred_err']:.2f} |" for z in O['without_night']]
L = ['| Image | First program | Second program |', '|---|---|---|']
for n in sorted({q['image'] for q in Q if not q.get('counts')} - {p['image'] for p in P}):
    c = []
    for g in ('first', 'second'):
        q = [x for x in Q if x['image'] == n and x['program'] == g]; c.append('nothing within 1.5 arcsec' if not q else q[0]['result'] if 'result' in q[0] else '; '.join(f"S/N {x['sn']:.1f}, {x['from_orbit_arcsec'][0]:+.2f}, {x['from_orbit_arcsec'][1]:+.2f} from the orbit, {'accepted' if x['accepted'] else 'rejected'}" for x in q))
    L.append(f"| {n} | {c[0]} | {c[1]} |")
for k, v in dict(POSITIONS=T, ORBIT=E, RULES=R, GROUPS=G, NIGHTS=N, LEFT=L).items(): t = t.replace(f'<!--{k}-->', '\n'.join(v))
open(H + '../RESULT.md', 'w').write(t); print(len(t.split()), 'words')
