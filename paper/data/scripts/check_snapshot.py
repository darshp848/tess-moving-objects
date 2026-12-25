"""Which fields did session V (branch wider) count?  Rebuild the state of the branches at a time and compare with
origin/wider:results/wider/misses.json (121 fields per range, 100 fast and 234 slow known objects under V 22)."""
import sys, re
from common import *
recs, _ = load(); S = {q['key']: q for q in recs if q['group'] == 'survey'}
for T in sys.argv[1:] or ('2026-12-24 16:45', '2026-12-24 16:51', '2026-12-24 16:55', '2026-12-24 17:03'):
    seen = {}
    for b in BRANCHES + ['origin/linker']:
        h = git('rev-list', '-1', f'--before={T} +0000', b).strip()
        if not h: continue
        for f in git('ls-tree', '-r', '--name-only', h, 'results').splitlines():
            p = Path(f)
            if p.parent.name in PARTS and re.fullmatch(r's0\d+_\d_\d(_slow)?\.json', p.name) and 'epoch2' not in f and 'gates' not in f:
                m = re.match(r's(\d+)_(\d)_(\d)(_slow)?', p.name); seen.setdefault((int(m[1]), int(m[2]), int(m[3]), 'slow' if m[4] else 'fast'), (b, f))
    out = {}
    for m in ('fast', 'slow'):
        ks = [k for k in seen if k[3] == m and k in S]
        K = [o for k in ks for o in S[k]['r']['known_in_range'] if o['on_chip'][1] - o['on_chip'][0] >= 20 and o['r'] >= 4.5]
        hit = lambda o: (o['z'] or 0) >= 7.5
        out[m] = dict(fields=len(ks), n22=sum(o['V'] < 22 for o in K), found22=sum(o['V'] < 22 and hit(o) for o in K), bins=[(sum(hit(o) for o in K if a <= o['V'] < b), sum(a <= o['V'] < b for o in K)) for a, b in ((0, 21), (21, 21.5), (21.5, 22), (22, 22.5))], fwd75=sum(S[k]['r']['count']['fwd']['7.5'] for k in ks), rev75=sum(S[k]['r']['count']['rev']['7.5'] for k in ks))
        miss = sorted(set(k for k in S if k[3] == m) - set(ks)); out[m]['not yet there'] = [k[:3] for k in miss]
    print(T); [print('  ', m, o) for m, o in out.items()]
print('wider: fast 121 fields, V bins', '28/33 25/28 30/39 19/62 (all orbit classes added), fwd 323 rev 50; slow 121 fields, 57/61 43/52 85/121 88/284, fwd 387 rev 27')
