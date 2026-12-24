"""Makes the table of NOTES.md from the JSON files."""
import json, os
print('| Object | Sum | Images | Nights | Published S/N | Found again | Lowest without one night (night) | R there | Heaviest night: weight | Largest signal share | Region searched (95%) | Highest displaced search, full / without that night | Verdict |\n|' + '---|' * 13)
for o, f in (('A8', 'a8'), ('A14', 'a14'), ('A3', 'a3'), ('A10', 'a10')):
    if not os.path.exists(f + '.json'): continue
    for k, r in json.load(open(f + '.json')).items():
        n = r['published']; v = r['verdict']
        if k == '2018 wide': v = 'information only: filter chosen after a look'
        print(f"| {o} | {k} | {r['images']} | {r['nights']} | {n['sn']} ({n['images']} images) | {r['sn_full']} | **{r['lowest_F']}** ({r['lowest_F_night']}) | {r['R_there'] if r['R_there'] is not None else 'none'} | {100*r['largest_weight_share']:.0f}% ({r['largest_weight_night']}) | {100*r['largest_signal_share']:.0f}% ({r['largest_signal_night']}) | " + (f"{r['region95_arcsec']:.1f} arcsec, {r['orbits']} orbits x {r['shifts']} shifts" if r['orbits'] > 1 else 'exact place, no search') + f" | {r['displaced_max']} / {r['displaced_max_without_worst_night']} ({r['displaced']}) | {v} |")
print('\n| Object, sum | Even source: S/N, lowest without one night | Source in one night: S/N, lowest |\n|---|---|---|')
for o, f in (('A8', 'a8'), ('A14', 'a14'), ('A3', 'a3'), ('A10', 'a10')):
    if not os.path.exists(f + '.json'): continue
    for k, r in json.load(open(f + '.json')).items():
        p = r.get('planted')
        if p: e = p.get('even'); q = p.get('one night'); print(f"| {o} {k} | {e['sn']}, {e['lowest_F']} | " + (f"{q['sn']}, {q['lowest_F']} |" if q else 'not run |'))
