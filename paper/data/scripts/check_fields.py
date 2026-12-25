"""Compare the fields found in the result files with origin/lead:results/checks/fields_done.json, and print pooled counts."""
import collections, csv, io
from common import *
recs, dup = load()
fd = json.loads(git('show', 'origin/lead:results/checks/fields_done.json'))
for k, v in fd.items(): print(k, len(v))
for g in ('survey', 'gates', 'epoch2'):
    for m in ('fast', 'slow'):
        S = {q['key'][:3] for q in recs if q['group'] == g and q['key'][3] == m}; F = {tuple(x) for x in fd[f'{g}_{m}']}
        print(g, m, 'in files, not in list:', [(k, [q['branch'] + ':' + q['path'] for q in recs if q['key'] == (*k, m)]) for k in sorted(S - F)], '| in list, not in files:', sorted(F - S))
e = {q['key'][:3] for q in recs if q['group'] == 'epoch2'}; f2 = {tuple(x) for k in ('epoch2_fast', 'epoch2_slow') for x in fd[k]}
print('distinct second-look fields: list', len(f2), 'files', len(e), 'extra', sorted(e - f2), '| both ranges in list', len({tuple(x) for x in fd['epoch2_fast']} & {tuple(x) for x in fd['epoch2_slow']}))
p = {q['key'][:3] for q in recs if q['group'] == 'survey-p'}; old = {q['key'][:3] for q in recs if q['group'] != 'survey-p'}
print('survey-p', len(p), sorted(p), 'also in the main run:', sorted(p & old)); print('second look also in survey or test:', sorted(e & {q['key'][:3] for q in recs if q['group'] in ('survey', 'gates')}))
T = ('6.5', '6.75', '7', '7.25', '7.5', '7.75', '8', '9')
for m in ('fast', 'slow'):
    for g in ('survey', 'gates', 'epoch2', 'survey-p'):
        S = [q for q in recs if q['group'] == g and q['key'][3] == m]
        print(g, m, len(S), {t: (sum(q['r']['count']['fwd'][t] for q in S), sum(q['r']['count']['rev'][t] for q in S)) for t in T}, 'noisy', [q['key'] for q in S if q['r'].get('noisy')])
F = list(csv.DictReader(io.StringIO(git('show', 'origin/lead:FIELDS.csv')))); K = {(int(r['sector']), int(r['cam']), int(r['ccd'])) for r in F}
S = {q['key'][:3] for q in recs if q['group'] == 'survey'}; print('FIELDS.csv', len(F), 'searched but not in FIELDS.csv', sorted(S - K), 'in FIELDS.csv, not searched as survey', sorted(K - S))
print('other keys of records:', collections.Counter(k for q in recs for k in q['r']))
print('load+clean+search+depth seconds, median by mode:')
import statistics
for g in ('survey', 'survey-p'):
    for m in ('fast', 'slow'):
        S = [q['r'].get('seconds', {}) for q in recs if q['group'] == g and q['key'][3] == m]; ks = collections.Counter(k for s in S for k in s)
        print(' ', g, m, {k: (statistics.median(s[k] for s in S if k in s), n) for k, n in ks.items()}, 'sum median', statistics.median(sum(s.values()) for s in S if s), 'n with seconds', sum(bool(s) for s in S), 'total h', round(sum(sum(s.values()) for s in S) / 3600, 2))
    fr = {q['key'][:3]: (q['r'].get('frames'), q['r'].get('bins'), q['key'][3]) for q in recs if q['group'] == g and q['key'][3] == ('fast')}; fr2 = {q['key'][:3]: q['r'].get('frames') for q in recs if q['group'] == g}
    print('  frames total over distinct fields', g, sum(v or 0 for v in fr2.values()), 'fields', len(fr2), 'missing', sum(v is None for v in fr2.values()), 'min/max', min(v for v in fr2.values() if v), max(v for v in fr2.values() if v))
al = {q['key'][:3]: q['r'].get('frames') for q in recs}; print('frames over all distinct fields', sum(v or 0 for v in al.values()), len(al)); al = {q['key'][:3]: q['r'].get('frames') for q in recs if q['group'] != 'survey-p'}; print('  without survey-p', sum(v or 0 for v in al.values()), len(al))
