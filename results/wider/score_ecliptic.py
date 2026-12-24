"""Score the two ecliptic test chips against the pass line in PLAN.md. Needs MPCORB (path in q.py) for opposition counts."""
import json, gzip, re
M = {}
for l in gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz', 'rt', errors='ignore'):
    if len(l) >= 194: M[re.sub(r'\s+', ' ', l[166:194].strip())] = int(l[123:126].strip() or 0)
tot = {}
for chip in ('1_3', '1_1'):
    for mode, suf in (('fast', ''), ('slow', '_slow')):
        r = json.load(open(f'results/part-wider/s0044_{chip}{suf}.json'))
        K = [o for o in r['known_in_range'] if o['V'] <= 22 and o['r'] >= 4.5 and o['on_chip'][1] - o['on_chip'][0] >= 20 and M.get(o['name'], 0) >= 2]
        good = [h for h in r['peaks']['fwd'] if h['good'] and h['z'] >= 7.5]
        hit = [o for o in K if any(o['name'] in [q['name'] for q in h.get('known', [])] for h in good)]
        unm = [h for h in good if not h.get('known')]
        t = tot.setdefault(mode, [0, 0]); t[0] += len(hit); t[1] += len(K)
        print(chip, mode, 'bright sound known listed', len(hit), 'of', len(K), '| fwd', r['count']['fwd']['7.5'], 'rev', r['count']['rev']['7.5'], '| listed with no match', len(unm), '| missed', [(o['name'], o['V']) for o in K if o not in hit])
print(tot)
