"""merge.py OUT s10/res.json [s13/res.json]: one results.json and a table for README.md (printed)."""
import sys, json
o = {}
for f in sys.argv[2:]:
    d = json.load(open(f)); o[d['field']] = d; r = d['region']; print(f"\n**{d['field']}**, x {r['x0']} to {r['x0']+r['nx']}, y {r['y0']} to {r['y0']+r['ny']}, {d['n_fakes']} fakes\n\n| Method | Noise, e/s | Light left | Median S/N | V 20 | 21 | 22 | 22.5 | Median S/N over ours (95%) | Median of single ratios (95%, n) | Known objects, S/N |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for m, q in d['methods'].items():
        a = q.get('ratio_to_first', {}).get('all'); b = q.get('median_of_ratios'); fa = f'{a[0]:.2f} ({a[1]:.2f} to {a[2]:.2f})' if a else '1'; fb = f'{b[0]:.2f} ({b[1]:.2f} to {b[2]:.2f}, {b[3]})' if b else '1'
        print(f"| {m} | {q['noise_pixel'][2]:.2f} | {q['share_median']:.2f} | {q['sn_median']:.1f} | " + ' | '.join(f'{v:.1f}' for v in q['sn_by_V'].values()) + f" | {fa} | {fb} | {', '.join(f'{v:.1f}' for v in q['known'].values())} |")
    print('\nKnown objects, in this order: ' + ', '.join(f"{q['name']} (V {q['V']})" for q in d['objects'] if q['kind'] == 'known') + '.')
json.dump(o, open(sys.argv[1], 'w'), separators=(',', ':'))
