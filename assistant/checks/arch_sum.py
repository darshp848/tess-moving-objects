"""Summarise arch_hits.json: exposures by instrument and year, then DECam and other wide-camera exposures by night, and which are used already."""
import collections, json, sys
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8'); S = r'.'
H = json.load(open(S + r'\arch_hits.json')); J = json.load(open(S + r'\peak3_v2.json')); f = lambda s: datetime.fromisoformat(s[:19]); used = [f(o['utc_mid']) for o in J['observations'] if o['obscode'] == 'W84']
R = [(*k.split('|'), h) for k, h in H.items()]; print(len(R), 'exposures;', sorted(collections.Counter((i, t[:4]) for i, t, h in R).items()))
N = collections.defaultdict(list)
for i, t, h in R:
    if 'newfirm' in i.lower(): continue
    N[(t[:10], i)].append((t, h))
for (d, i), v in sorted(N.items()):
    v.sort(key=lambda z: z[0]); g = [z for z in v if (abs(z[1]['dx']) < 1.0 and abs(z[1]['dy']) < 1.0)]
    print(d, i, len(v), 'exp:', '; '.join(f"{t[11:19]} {h['f'][:2].strip()} {h['s']:.0f}s ({h['dx']:+.2f},{h['dy']:+.2f}) {h['p']} {'+'.join(sorted({y[:3] for y in h['types']}))}{' USED' if any(abs((f(t) - u).total_seconds()) < 5 for u in used) else ''}" for t, h in v[:6]), '...' if len(v) > 6 else '')
