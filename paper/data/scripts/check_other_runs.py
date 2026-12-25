"""Every full-field result file (has 'count' and 'known_in_range') on any branch: which fields are in no group of common.load()?"""
import re, collections
from common import *
recs, dup = load(); have = {q['key']: q['group'] for q in recs}; seen = {}; blobs = {}
for b in git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').split():
    if '/' not in b or b == 'origin/HEAD': continue
    for l in git('ls-tree', '-r', b, 'results', 'survey-p').splitlines():
        meta, f = l.split('\t'); h = meta.split()[2]; p = Path(f)
        if not re.fullmatch(r's0\d+_\d_\d(_slow|_fast)?\.json', p.name): continue
        if h not in blobs:
            try: r = json.loads(git('cat-file', 'blob', h)); blobs[h] = ((r['sector'], r['cam'], r['ccd'], r['mode']), r['count'], r.get('tiles'), r['count']['fwd'].get('7.5'), r['count']['rev'].get('7.5')) if isinstance(r, dict) and 'count' in r and 'known_in_range' in r else None
            except Exception as e: blobs[h] = None
        if blobs[h]: seen.setdefault((p.parent.name, p.name), []).append((b, h))
by = collections.defaultdict(list)
for (d, n), v in seen.items():
    for h in {h for _, h in v}: by[blobs[h][0]].append((d, sorted({b for b, x in v if x == h})[:3], blobs[h][2], blobs[h][3:]))
new = {k: v for k, v in by.items() if k not in have}
print('fields and ranges with a full result file on some branch but in no group:', len(new), 'distinct fields', len({k[:3] for k in new}))
for k, v in sorted(new.items()): print(' ', k, v)
print('extra directories for fields already in a group:'); c = collections.Counter(d for k, v in by.items() if k in have for d, *_ in v); print(c)
print('distinct fields on all branches', len({k[:3] for k in by}), 'main+survey-p groups', len({k[:3] for k in have}))
