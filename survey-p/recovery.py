"""How deep did a field go, judged on real objects?   python survey-p/recovery.py SECTOR CAM CCD [SECTOR CAM CCD ...] [--dir results/part-p]
Uses `known_in_range` of the field's result files: objects beyond 4.5 au, 20 days or more on the chip. Found means a peak of z >= 7.5 matched by the
pipeline (0.5 px/day), or a peak that survey-p/known/ names (up to 1.5 px/day). Comets and orbits of one opposition (or U 6 to 9) are counted apart.
The limits: catalogue V can be wrong by 0.3 mag or more, and objects are counted once per sector."""
import argparse, json, re, numpy as np
from pathlib import Path
import os
HERE = Path(__file__).resolve().parent; DATA = Path(os.environ.get('DESKDATA', '/home/user/deskdata')); BINS = [0, 19, 20, 20.5, 21, 21.5, 22, 22.5, 23, 24]
norm = lambda s: re.sub(r'\s+', ' ', str(s)).strip()
_C = {}
def quality():
    if not _C:
        z = np.load(DATA / 'objects.npz'); ok = z['q'] > 3.5
        for n, u, a, k in zip(z['name'][ok], z['U'][ok], z['arc'][ok], z['kind'][ok]): _C[norm(n)] = 'comet' if k == 'C' else 'poor' if 'days' in str(a) or str(u) in '6789 ' or not str(u).strip() else 'sound'
    return _C
def rows(d, s, c, k):
    out = []
    for m, f in (('fast', ''), ('slow', '_slow')):
        p = Path(d) / f's{s:04}_{c}_{k}{f}.json'
        if not p.exists(): continue
        named = {}; q = HERE / f'known/s{s:04}_{c}_{k}.json'
        if q.exists():
            for r in json.load(open(q))['peaks']:
                if r['mode'] == m and r['class'] == 'KNOWN' and r['known'] and r['known'][0]['sure'] == 'known': named[norm(r['known'][0]['name'])] = r['z']
        for o in json.load(open(p))['known_in_range']:
            if o.get('r', 99) <= 4.5 or o['on_chip'][1] - o['on_chip'][0] < 20: continue
            n = norm(o['name']); out.append(dict(mode=m, name=n, V=o['V'], z=o['z'] or 0., named=named.get(n, 0.), rate=o['rate'], kind=quality().get(n, 'comet' if '/' in n else 'not in list')))
    return out
def table(R, zmin=7.5, log=print):
    res = {}
    for m in ('fast', 'slow'):
        S = [r for r in R if r['mode'] == m and r['kind'] == 'sound']; hit = lambda r: max(r['z'], r['named']) >= zmin; T = []
        for a, b in zip(BINS, BINS[1:]):
            q = [r for r in S if a <= r['V'] < b]
            if q: T.append((a, b, sum(map(hit, q)), len(q)))
        x = {k: (sum(hit(r) for r in R if r['mode'] == m and r['kind'] == k), sum(r['mode'] == m and r['kind'] == k for r in R)) for k in ('poor', 'comet', 'not in list')}
        log(f"{m}: sound orbits " + ('  '.join(f'V {a:g}-{b:g}: {h}/{n}' for a, b, h, n in T) or 'none') + '   | apart: ' + ', '.join(f'{k} {h}/{n}' for k, (h, n) in x.items() if n)); miss = sorted((r for r in S if not hit(r) and r['V'] < 21.5), key=lambda r: r['V'])[:6]
        if miss: log('   brightest not found:', '; '.join(f"{r['name']} V {r['V']} {r['rate']} px/d (best z {max(r['z'], r['named']):.1f})" for r in miss))
        res[m] = dict(bins=T, apart=x)
    return res
if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('field', type=int, nargs='+'); A.add_argument('--dir', default=str(HERE.parent / 'results/part-p')); a = A.parse_args(); R = []
    for i in range(0, len(a.field), 3): f = a.field[i:i + 3]; r = rows(a.dir, *f); R += r; print('S%d %d-%d' % tuple(f)); table(r)
    if len(a.field) > 3: print('all together'); table(R)
