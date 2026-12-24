"""Peaks of all branches (z >= 7, after cuts) whose summed weight is a small part of the field's usual weight.  python -I tools/h/lowweight.py"""
import json, re, subprocess, statistics as st
G = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True).stdout; seen = set(); n = dict(fwd=0, rev=0); K = {}
for b in ['HEAD', 'origin/lead', *(f'origin/survey-{x}' for x in 'bcdejmn')]:
    for f in G('ls-tree', '-r', '--name-only', b, 'results').split():
        m = re.search(r'/(s\d{4}_\d_\d(_slow)?)\.json$', f)
        if not m or m[1] in seen: continue
        r = json.loads(G('show', f'{b}:{f}'))
        if 'peaks' not in r or 'mode' not in r: continue
        seen.add(m[1]); w = {s: [(sum(h['segd']), h) for h in r['peaks'][s] if h['good']] for s in ('fwd', 'rev')}; a = [x for s in w for x, _ in w[s]]
        if len(a) < 3: continue
        md = st.median(a)
        for s in w:
            for x, h in w[s]:
                if h['z'] >= 7:
                    n[s] += 1
                    if h['z'] >= 7.5:
                        q = x / md; c = '0 to 5%' if q < .05 else '5 to 10%' if q < .1 else '10 to 20%' if q < .2 else '20 to 50%' if q < .5 else 'over 50%'; g = 'rev' if s == 'rev' else 'fwd known' if h.get('known') else 'fwd unmatched'
                        K.setdefault(c, {}).setdefault(g, []).append(h['z'])
                    if s == 'rev' and h['z'] >= 9 and x >= .2 * md: print(f"NORMAL WEIGHT {b[7:] or 'mine'} {m[1]} rev z {h['z']:.1f} x {h['x']:.0f} y {h['y']:.0f} weight {x:.0f} of usual {md:.0f}")
                    if x < .2 * md: print(f"{b[7:] or 'mine'} {m[1]} {s} z {h['z']:.1f} x {h['x']:.0f} y {h['y']:.0f} weight {x:.1f} of usual {md:.0f}", [o['name'] for o in h.get('known', [])])
print(len(seen), 'results; peaks at z >= 7:', n)
for c in ('0 to 5%', '5 to 10%', '10 to 20%', '20 to 50%', 'over 50%'): print(c, {g: len(v) for g, v in sorted(K.get(c, {}).items())}, 'of these z >= 9:', {g: sum(z >= 9 for z in v) for g, v in sorted(K.get(c, {}).items())})
