"""Builds the list in open/RESULT.md from open/verdicts.json (one entry per signal: group, reason) and open/head.md."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = json.load(open(R + '/tracks.json')); V = json.load(open(R + '/verdicts.json')); G = ['seen again', 'false', 'known to others', 'open']; n = {g: [t for t in T if V[t['no']][0] == g] for g in G}; assert sum(map(len, n.values())) == 64
b = '| | Count | Signals |\n|---|---|---|\n' + '\n'.join(f"| {g} | {len(n[g])} | {', '.join(t['no'] for t in n[g])} |" for g in G); o = open(R + '/head.md').read().replace('{SECOND}', open(R + '/line_second.txt').read().strip()).replace('{C54LINE}', open(R + '/line_c54.txt').read().strip()).replace('{C50LINE}', open(R + '/line_c50.txt').read().strip()).replace('{COUNTS}', b).replace('{KNOWNLINE}', f"Another {len(n['known to others'])} belong to others, {len(n['false'])} are false, {len(n['open'])} stay open.")
for g in G:
    o += f'\n\n## {g[0].upper() + g[1:]} ({len(n[g])})\n\n| | Signal | z | Reason |\n|---|---|---|---|\n' + '\n'.join(f"| {t['no']} | {t['name']} | {t['z']:.1f} | {V[t['no']][1]} |" for t in n[g])
open(R + '/RESULT.md', 'w').write(o + '\n'); print({g: len(v) for g, v in n.items()})
