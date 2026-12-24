"""python table.py > prints the table of NOTES.md from the JSON files"""
import json, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print('| Object, sum | Images (published) | Nights | Published S/N | Found again (highest over the rebuilt set) | Lowest S/N, one night out (F) and the night | R | Heaviest night, share of weight | Largest share of signal | 95% extent of the set (arcsec) | Highest displaced | Verdict | No search, published final orbit: S/N, lowest |\n|' + '---|' * 13)
for n in ('A21', 'A22', 'A11', 'A13'):
    if not os.path.exists(f'{D}/{n}.json'): print(f'| {n} | ' + '| ' * 10 + ' not tested | |'); continue
    J = json.load(open(f'{D}/{n}.json'))
    for w, r in J['windows'].items():
        P = r['P_published_final_orbit_no_search']; q = r.get('search') or P; s = 'search' in r; e = r['set']['extent95_arcsec_smallest_and_largest'] if s else None
        print(f"| {n} {w}, days {', '.join(f'{a} to {b}' for a, b in r['days'])} | {q['images']} ({r['published_images']}) | {q['nights']} | {r['published_sn']} | {str(q['sn']) + ('' if r['back_within_10_percent'] else ' (not within 10%)') if s else 'search not repeated'} | {str(q['lowest_F']) + ', ' + q['lowest_F_night'] if s else '-'} | {q['lowest_R'] if s else '-'} | {q['heaviest']['weight_share']:.1%}, {q['heaviest']['night']} | {q['most_signal']['signal_share']:.1%}, {q['most_signal']['night']} | {f'{e[0]} to {e[1]}' if s else '-'} | {str(r['displaced']['highest']) + ' of ' + str(r['displaced']['n']) if s else '-'} | {r['verdict'] if s else 'not tested (made the orbit)'} | {P['sn']}, {P['lowest_F']} |")
    P = J.get('all_windows_published_final_orbit_no_search')
    if P: print(f"| {n} all windows | {P['images']} | {P['nights']} | - | - | - | - | {P['heaviest']['weight_share']:.1%} | {P['most_signal']['signal_share']:.1%} | 0 | - | (fitted to these images) | {P['sn']}, {P['lowest_F']} |")
