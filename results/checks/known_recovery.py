"""Known objects beyond 4.5 au found blind in the survey fields of all branches: on the chip 20 days or more, z 7.5 or more. Gate and second-epoch fields not counted. Asteroids on their loops (r below 4.5 au, curved paths) are left out."""
import json, search.collect as c
out = {}; seen = set(); miss = []
for b, f, r in c.files():
    k = (r['sector'], r['cam'], r['ccd'], r['mode'])
    if 'epoch2' in f or 'gates' in f or k in seen: continue
    seen.add(k); q = out.setdefault(r['mode'], dict(fields=0, forward=0, reversed=0, bins={})); q['fields'] += 1; q['forward'] += r['count']['fwd']['7.5']; q['reversed'] += r['count']['rev']['7.5']
    for o in r['known_in_range']:
        if o['on_chip'][1] - o['on_chip'][0] < 20 or o['r'] < 4.5: continue
        v = o['V']; g = next((n for n, lo, hi in (('under 20', 0, 20), ('20-21', 20, 21), ('21-21.5', 21, 21.5), ('21.5-22', 21.5, 22), ('22-22.5', 22, 22.5)) if lo <= v < hi), None)
        if g: a = q['bins'].setdefault(g, [0, 0]); a[1] += 1; hit = (o['z'] or 0) >= 7.5; a[0] += hit
        if g and not hit and v < 21.5: miss.append([*k, o['name'], v, round(o['rate'], 1), round(o['r'], 1), round(o['x']), round(o['y']), o['z']])
json.dump(dict(pooled=out, missed_brighter_than_21_5=miss), open('results/checks/known_recovery.json', 'w'), indent=0); print(json.dumps(out)); print(*miss, sep='\n')
