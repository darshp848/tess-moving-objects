"""Summary of c_nullchain.json: joins per shifted chain, share of night tests that would join, spread of the shares."""
import json, numpy as np
R = json.load(open('/home/user/tess-moving-objects/survey-p/follow/P4review/c_nullchain.json')); real = R.pop('0,0'); J = []; sh = []; nt = 0; stop = 0; big = []
for k, rows in R.items():
    j = sum(q.get('joined', False) for q in rows); J.append(j); stop += any('stopped' in q.get('note', '') for q in rows)
    for q in rows:
        if 'share' in q: nt += 1; sh.append(q['share']); (q['joined'] and big.append((k, q['utc'], q['sn'], q['share'], q['region'])))
sh = np.array(sh); J = np.array(J)
print('real place: joined', sum(q.get('joined', False) for q in real), 'of', sum('share' in q for q in real))
print('shifted chains', len(J), 'night tests', nt, 'joins', int(J.sum()), 'chains with 0, 1, 2, 3+ joins', [(J == 0).sum(), (J == 1).sum(), (J == 2).sum(), (J >= 3).sum()], 'most', int(J.max()), 'chains stopped by an impossible orbit', stop)
print('share <= 0.02: %.4f of tests; <= 0.05: %.4f; <= 0.5: %.3f; joined (with S/N >= 3.5): %.4f' % ((sh <= .02).mean(), (sh <= .05).mean(), (sh <= .5).mean(), J.sum() / nt))
for b in big: print('  join', b)
json.dump(dict(chains=len(J), night_tests=nt, joins=int(J.sum()), joins_per_chain=[int(v) for v in J], share_le_0p02=float((sh <= .02).mean()), join_rate=float(J.sum() / nt), joins_list=big), open('/home/user/tess-moving-objects/survey-p/follow/P4review/h_nullsummary.json', 'w'))
