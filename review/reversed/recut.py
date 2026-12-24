"""Apply the current cuts (search/cuts.py at 0af6b87) to every saved peak and compare with the stored `good` flag.
Fields run at 35ee0c5 used the older slow-range segment test. Peaks that pass only now have no local S/N scaling.
  python review/reversed/recut.py"""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from search import cuts
P = json.load(open('/home/user/work-r/reversed/peaks.json')); c = collections.Counter(); tot = collections.Counter()
for p in P:
    h = {k: v for k, v in p.items() if v is not None}; g = bool(cuts.good(h, mode=p['mode']))
    for thr in (6.5, 7.5):
        if p['z'] >= thr:
            tot[(p['mode'], p['dir'], thr, 'stored')] += p['good']; tot[(p['mode'], p['dir'], thr, 'current cuts')] += g
            if g != p['good']: c[(p['field'], p['mode'], p['dir'], f'z>={thr}', 'passes only now' if g else 'fails now')] += 1
for k, v in sorted(c.items()): print(*k, v)
print('totals (known objects included):')
for k, v in sorted(tot.items()): print(' ', *k, v)
