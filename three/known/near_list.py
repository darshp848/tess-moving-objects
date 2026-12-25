"""Which objects get a joint fit with the places the Center gives out today: everything the orbit screens kept and the nearest misses. near_list.py ORB.json... COMETS.json -> OBJECT=NAME ..."""
import sys, json, re
P = []; C = json.load(open(sys.argv[-1]))
def nm(s):
    s = s.replace('(old)', '').strip()
    if re.match(r'^\(?\d{4} [A-Z]{2}\d*\)?$', s): return s.strip('()')
    m = re.match(r'^\(?(\d+)\)?\s', s + ' ');
    if m: return m[1]
    m = re.match(r'^([PCDXAI]/[^()]+?)\s*(\(|$)', s) or re.match(r'^(\d+[PDI])\b', s)
    if m: return m[1].strip()
    return s.strip('()') if re.match(r'^\(?\d{4} [A-Z]{2}\d*\)?$', s) else None
for f in sys.argv[1:-1]:
    for k, r in json.load(open(f))['res'].items():
        for x in r['kept'] + r['nearest'][:3]:
            if any(v is not None for v in x['sep_deg']): P.append((k, nm(x['name'])))
for k, r in C.items():
    for x in r['comets'] + r['others_nearest'][:2] + r['others_e_over_015'][:3]: P.append((k, nm(x['name'])))
P += [('A35', '2025 VE39'), ('A33', '2025 RY11'), ('A34', 'C/2017 U5'), ('A34', 'P/2011 JB15')]          # named in open/KNOWN.md or by the comet list
S = sorted({p for p in P if p[1]}); print('\n'.join(f'{a}={b}' for a, b in S))
