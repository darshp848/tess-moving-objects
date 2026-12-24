import json,sys
a=json.load(open(sys.argv[1])); print('| Window from mid-sector | Usable images | New images only, at places predicted by the older orbits | All images so far |\n|---|---|---|---|')
for w in a['windows']: print(f"| {w['window'][0]:.0f} to {w['window'][1]:.0f} days | {w['images']} | "+(f"S/N {w['new_only_best']:.1f}. 300 shifted places: median {w['null_median']:.1f}, largest {w['null_max']:.1f}" if 'new_only_best' in w else 'first fit')+f" | S/N {w['z_all']:.1f}, r {w['rmag']:.2f} |")
print('\nOrbit after the last window, 16 / 50 / 84%: '+'; '.join(f"{k} {' / '.join(map(str,v))}" for k,v in a['windows'][-1]['elements'].items())+'.')
