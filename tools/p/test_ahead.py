"""Does the chance expected before a field is searched agree with the c1 measured after it? Pairs already linked."""
import json, sys, numpy as np, ahead, lite
R = json.load(open(sys.argv[1])); P = {p['id']: p for p in R['peaks'] if p['dir'] == 'fwd'}; fw = [q for q in P.values() if not q['known']]
for q in fw: q['ecl'] = ahead.pool_rates(q)
nl = {m: np.median([sum(1 for q in R['peaks'] if tuple(q['key']) == (l[0], m) and q['dir'] == d and not q['known']) for l in R['lists'] if l[1] == m for d in ('fwd', 'rev')]) for m in ('fast', 'slow')}; print('typical list', nl)
for a, b in (('s3-1-3-slow-374-1776', 's30-1-3-slow-48-1741'), ('s23-1-2-slow-729-253', 's50-1-2-slow-1306-212'), ('s19-1-4-slow-72-1900', 's73-1-3-slow-1918-1537'), ('s9-1-4-fast-184-50', 's23-1-3-fast-1045-196')):
    f = tuple(int(v) for v in b.split('-')[0][1:].split() + b.split('-')[1:3]); m = b.split('-')[3]; ahead.headers([f[0]], (f[1],), (f[2],)); c = ahead.chance_ahead((P[a], f, [q for q in fw if q['key'][1] == m], max(nl[m], 4), 7)); n = [sum(tuple(q['key']) == (f"s{f[0]:04}_{f[1]}_{f[2]}", m) and q['dir'] == d for q in R['peaks']) for d in ('fwd', 'rev')]; c1 = next(r['c1'] for r in R['links'] if r['A'] == a and r['B'] == b and r['kind'] == 'real'); print(a, f, f'expected before {c:.3f}, measured after {c1:.3f} with a list of {np.mean(n):.0f}; scaled to that length {c * np.mean(n) / max(nl[m], 4):.3f}')
